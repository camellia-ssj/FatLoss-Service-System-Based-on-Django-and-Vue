<template>
  <div class="home">
    <el-card class="welcome-card">
      <h1>欢迎来到 FitLife</h1>
      <p>一站式减脂服务平台，助您健康生活</p>
    </el-card>
    
    <el-row :gutter="20" class="feature-cards">
      <el-col :span="6">
        <el-card shadow="hover" @click="$router.push('/data')">
          <el-icon :size="40" color="#409eff"><DataAnalysis /></el-icon>
          <h3>数据中心</h3>
          <p>记录和分析您的健身数据</p>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" @click="$router.push('/knowledge')">
          <el-icon :size="40" color="#67c23a"><Reading /></el-icon>
          <h3>知识库</h3>
          <p>学习健身和营养知识</p>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" @click="$router.push('/community')">
          <el-icon :size="40" color="#e6a23c"><ChatDotRound /></el-icon>
          <h3>社区</h3>
          <p>与健身爱好者交流分享</p>
        </el-card>
      </el-col>
      <el-col :span="6">
        <el-card shadow="hover" @click="$router.push('/shop')">
          <el-icon :size="40" color="#f56c6c"><ShoppingCart /></el-icon>
          <h3>商城</h3>
          <p>购买健身装备和营养品</p>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { DataAnalysis, Reading, ChatDotRound, ShoppingCart } from '@element-plus/icons-vue'
</script>

<style scoped lang="scss">
.home {
  .welcome-card {
    text-align: center;
    padding: 40px;
    margin-bottom: 30px;
    
    h1 {
      font-size: 36px;
      color: #303133;
      margin-bottom: 16px;
    }
    
    p {
      font-size: 18px;
      color: #909399;
    }
  }
  
  .feature-cards {
    .el-card {
      text-align: center;
      padding: 30px 20px;
      cursor: pointer;
      transition: transform 0.3s;
      
      &:hover {
        transform: translateY(-5px);
      }
      
      .el-icon {
        margin-bottom: 16px;
      }
      
      h3 {
        font-size: 20px;
        color: #303133;
        margin-bottom: 8px;
      }
      
      p {
        font-size: 14px;
        color: #909399;
      }
    }
  }
}
</style>
