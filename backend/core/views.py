from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from django.utils import timezone

from .models import HealthRecord, DailyPlan, Goal
from .serializers import HealthRecordSerializer, DailyPlanSerializer, GoalSerializer


BODY_RECORD_TYPES = {'height', 'weight', 'bust', 'waist', 'hip', 'bodyfat'}
WATER_TARGET_ML = 2000


def sync_goal_statuses(user):
    today = timezone.localdate()

    for goal in Goal.objects.filter(user=user, status='active'):
        # 只看目标创建日期（含）之后的最新体重记录来判定
        latest_weight_record = HealthRecord.objects.filter(
            user=user, record_type='weight', date__gte=goal.start_date
        ).first()
        latest_weight = float(latest_weight_record.value) if latest_weight_record else None

        if latest_weight is not None and latest_weight <= float(goal.target_weight):
            goal.status = 'completed'
            goal.final_weight = latest_weight
            goal.end_date = latest_weight_record.date
            goal.save(update_fields=['status', 'final_weight', 'end_date'])
            continue
        if today > goal.target_date:
            goal.status = 'failed'
            goal.final_weight = latest_weight
            goal.end_date = today
            goal.save(update_fields=['status', 'final_weight', 'end_date'])


# ─── Health Records ───────────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def health_records(request):
    if request.method == 'GET':
        record_type = request.query_params.get('type')
        days = int(request.query_params.get('days', 30))
        qs = HealthRecord.objects.filter(user=request.user)
        if record_type:
            qs = qs.filter(record_type=record_type)
        from datetime import timedelta
        cutoff = timezone.localdate() - timedelta(days=days)
        qs = qs.filter(date__gte=cutoff)
        serializer = HealthRecordSerializer(qs, many=True)
        return Response(serializer.data)

    data = request.data.copy()
    if data.get('record_type') == 'water':
        data.setdefault('date', str(timezone.localdate()))
        incoming_value = float(data.get('value') or 0)
        try:
            record = HealthRecord.objects.get(
                user=request.user,
                record_type='water',
                date=data['date']
            )
            data['value'] = round(float(record.value) + incoming_value, 2)
            serializer = HealthRecordSerializer(record, data=data, partial=True)
        except HealthRecord.DoesNotExist:
            serializer = HealthRecordSerializer(data=data)
    else:
        serializer = HealthRecordSerializer(data=data)

    if serializer.is_valid():
        serializer.save(user=request.user)
        sync_goal_statuses(request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def health_record_detail(request, pk):
    try:
        record = HealthRecord.objects.get(pk=pk, user=request.user)
    except HealthRecord.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'GET':
        return Response(HealthRecordSerializer(record).data)
    elif request.method == 'PUT':
        serializer = HealthRecordSerializer(record, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            sync_goal_statuses(request.user)
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    else:
        record.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET'])
@permission_classes([IsAuthenticated])
def health_summary(request):
    user = request.user
    today = timezone.localdate()
    sync_goal_statuses(user)

    def latest_value(rtype):
        record = HealthRecord.objects.filter(user=user, record_type=rtype).first()
        return float(record.value) if record else None

    def latest_body_record(rtype):
        return HealthRecord.objects.filter(user=user, record_type=rtype).first()

    weight_records = HealthRecord.objects.filter(user=user, record_type='weight').order_by('date')
    weight_loss = 0
    if weight_records.count() >= 2:
        weight_loss = round(float(weight_records.first().value) - float(weight_records.last().value), 1)
        weight_loss = max(0, weight_loss)

    latest_height = latest_value('height')
    latest_weight = latest_value('weight')
    bmi = None
    if latest_height and latest_weight:
        height_m = latest_height / 100
        if height_m > 0:
            bmi = round(latest_weight / (height_m * height_m), 1)

    today_water_record = HealthRecord.objects.filter(user=user, record_type='water', date=today).first()
    today_water = float(today_water_record.value) if today_water_record else 0
    water_progress = min(100, round((today_water / WATER_TARGET_ML) * 100)) if WATER_TARGET_ML else 0
    checked_in_today = user.last_check_in == today and today_water >= WATER_TARGET_ML

    return Response({
        'current_weight': latest_weight,
        'current_bodyfat': latest_value('bodyfat'),
        'current_height': latest_height,
        'current_bmi': bmi,
        'weight_loss': weight_loss,
        'today_water': today_water,
        'water_target': WATER_TARGET_ML,
        'water_progress': water_progress,
        'water_remaining': max(0, WATER_TARGET_ML - today_water),
        'check_in_ready': today_water >= WATER_TARGET_ML,
        'checked_in_today': checked_in_today,
        'latest_records': {
            rtype: HealthRecordSerializer(latest_body_record(rtype)).data if latest_body_record(rtype) else None
            for rtype in BODY_RECORD_TYPES
        },
        'check_in_count': user.check_in_count,
        'current_streak': user.current_streak,
        'last_check_in': user.last_check_in,
    })


# ─── Daily Plans ──────────────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def daily_plans(request):
    if request.method == 'GET':
        plan_date = request.query_params.get('date', str(timezone.localdate()))
        qs = DailyPlan.objects.filter(user=request.user, date=plan_date)
        return Response(DailyPlanSerializer(qs, many=True).data)

    data = request.data.copy()
    if 'date' not in data:
        data['date'] = str(timezone.localdate())
    serializer = DailyPlanSerializer(data=data)
    if serializer.is_valid():
        serializer.save(user=request.user)
        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def daily_plan_detail(request, pk):
    try:
        plan = DailyPlan.objects.get(pk=pk, user=request.user)
    except DailyPlan.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'PUT':
        serializer = DailyPlanSerializer(plan, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    else:
        plan.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


# ─── Goals ───────────────────────────────────────────────────────────────────

@api_view(['GET', 'POST'])
@permission_classes([IsAuthenticated])
def goals(request):
    if request.method == 'GET':
        sync_goal_statuses(request.user)
        qs = Goal.objects.filter(user=request.user)
        return Response(GoalSerializer(qs, many=True).data)

    serializer = GoalSerializer(data=request.data)
    if serializer.is_valid():
        Goal.objects.filter(user=request.user, status='active').update(status='failed')
        goal = serializer.save(user=request.user)

        # 同步将目标中填写的当前体重写入健康记录，保持数据一致
        today = timezone.localdate()
        existing = HealthRecord.objects.filter(
            user=request.user, record_type='weight', date=today
        ).first()
        if not existing:
            HealthRecord.objects.create(
                user=request.user,
                record_type='weight',
                value=goal.current_weight,
                date=today,
                note='创建减脂目标时自动记录',
            )

        return Response(serializer.data, status=status.HTTP_201_CREATED)
    return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['PUT', 'DELETE'])
@permission_classes([IsAuthenticated])
def goal_detail(request, pk):
    try:
        goal = Goal.objects.get(pk=pk, user=request.user)
    except Goal.DoesNotExist:
        return Response(status=status.HTTP_404_NOT_FOUND)

    if request.method == 'PUT':
        serializer = GoalSerializer(goal, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)
    else:
        deleted_status = goal.status
        goal.delete()
        if deleted_status == 'active':
            next_goal = Goal.objects.filter(user=request.user, status='failed').order_by('-created_at').first()
            if next_goal:
                next_goal.status = 'active'
                next_goal.save(update_fields=['status'])
        return Response(status=status.HTTP_204_NO_CONTENT)
