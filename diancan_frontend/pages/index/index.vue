<template>
  <view class="content">
    <!-- 顶部广告横幅 -->
    <view class="banner">
      <text class="discount">享200元优惠</text>
      <text class="time">15:20</text>
      <text class="save-money">(一单回本)</text>
    </view>

    <!-- 用户信息 -->
    <view class="user-info">
      <image :src="userInfo.avatar || 'https://placehold.co/80x80?text=头像'" mode="aspectFit"></image>
      <view class="user-details">
        <text class="greeting">Hi 你好 {{ userInfo.nickname || '用户' }}</text>
        <text class="vip-level">VIP·{{ userInfo.vipLevel || '普通会员' }}</text>
        <progress :percent="278" :stroke-width="6" activeColor="#FF9500" backgroundColor="#F2F2F2"></progress>
        <text class="progress-text">278/500</text>
        <view class="balance-info">
          <text>余额 {{ userInfo.balance || '0.00' }} </text>
          <text>积分 {{ userInfo.points || '0' }} </text>
          <text>优惠券 {{ userInfo.coupons || '0' }}</text>
        </view>
      </view>
    </view>

    <!-- AI推荐菜品区域 -->
    <view class="ai-recommendation">
      <view class="section-header">
        <image src="/static/icons/menu.svg" mode="aspectFit"></image>
        <text>AI为您推荐</text>
        <view class="refresh-btn" @click="refreshRecommendations">
          <image src="/static/icons/more.svg" mode="aspectFit"></image>
          <text>换一批</text>
        </view>
      </view>

      <!-- 菜品网格 -->
      <view class="dish-grid">
        <view class="dish-item" 
              v-for="dish in recommendedDishes" 
              :key="dish.id"
              :class="{ 'selected': selectedDishes.includes(dish.id) }"
              @click="toggleDishSelection(dish.id)">
          <view class="dish-checkbox">
            <image v-if="selectedDishes.includes(dish.id)" src="/static/icons/check.svg" mode="aspectFit"></image>
          </view>
          <image :src="dish.image" mode="aspectFit" class="dish-image"></image>
          <text class="dish-name">{{ dish.name }}</text>
          <text class="dish-price">{{ dish.price }}</text>
        </view>
      </view>
    </view>

    <!-- 偏好选择区域 -->
    <view class="preferences-section">
      <view class="section-header">
        <image src="/static/icons/star.svg" mode="aspectFit"></image>
        <text>口味偏好</text>
      </view>

      <view class="preference-options">
        <view class="preference-group" v-for="group in preferenceGroups" :key="group.type">
          <text class="preference-title">{{ group.title }}:</text>
          <view class="option-group">
            <view class="preference-option" v-for="option in group.options" :key="option.value" :class="getOptionClass(group.type, option.value)" @click="handleOptionSelect(group.type, option.value)">
               <text>{{ option.label }}</text>
            </view>
          </view>
        </view>
      </view>
    </view>

    <!-- 底部操作按钮 -->
    <view class="action-buttons">
      <button class="btn reset-btn" @click="resetSelection">重置选择</button>
      <button class="btn confirm-btn" @click="addToCart">加入购物车</button>
    </view>

    <!-- 底部导航栏 -->
    <FooterNav />
  </view>
</template>

<script>
// 移除Axios导入
// 引入配置文件
import { BASE_URL } from '@/config.js';
// 引入 FooterNav 组件
import FooterNav from '@/components/FooterNav.vue';

export default {
  components: {
    FooterNav
  },
  data() {
    return {
      userInfo: {},
      recommendedDishes: [
        { id: 1, name: '麻辣香锅', image: 'https://placehold.co/200x200?text=麻辣香锅', price: '¥88' },
        { id: 2, name: '宫保鸡丁', image: 'https://placehold.co/200x200?text=宫保鸡丁', price: '¥48' },
        { id: 3, name: '水煮鱼', image: 'https://placehold.co/200x200?text=水煮鱼', price: '¥98' },
        { id: 4, name: '红烧肉', image: 'https://placehold.co/200x200?text=红烧肉', price: '¥68' },
        { id: 5, name: '清蒸鲈鱼', image: 'https://placehold.co/200x200?text=清蒸鲈鱼', price: '¥128' },
        { id: 6, name: '北京烤鸭', image: 'https://placehold.co/200x200?text=北京烤鸭', price: '¥198' }
      ],
      selectedDishes: [],
      preferences: {
        flavor: 'spicy',
        cuisine: 'chinese',
        allergy: []
      },
      // 偏好选项数据
      preferenceGroups: [
        {
          type: 'flavor',
          title: '口味',
          options: [
            { value: 'spicy', label: '辣' },
            { value: 'sweet', label: '甜' },
            { value: 'savory', label: '咸鲜' },
            { value: 'sour', label: '酸' }
          ],
          isMultiple: false
        },
        {
          type: 'cuisine',
          title: '菜系',
          options: [
            { value: 'chinese', label: '中餐' },
            { value: 'western', label: '西餐' },
            { value: 'japanese', label: '日料' },
            { value: 'korean', label: '韩餐' }
          ],
          isMultiple: false
        },
        {
          type: 'allergy',
          title: '忌口',
          options: [
            { value: 'seafood', label: '海鲜' },
            { value: 'peanut', label: '花生' },
            { value: 'gluten', label: 'gluten' }  // 修复空格问题
          ],
          isMultiple: true
        }
      ]
    };
  },
  created() {
    // 尝试获取用户信息
    this.fetchUserInfo();
    // 获取AI推荐菜品
    this.fetchAIRecommendations();
  },
  methods: {
    // 添加新的获取用户信息方法
    fetchUserInfo() {
      uni.request({
        url: `${BASE_URL}/api/user-info`,
        method: 'GET',
        success: (res) => {
          this.userInfo = res.data || {};
        },
        fail: (err) => {
          console.error('Error fetching user info:', err);
          this.userInfo = {};
        }
      });
    },

    getOptionClass(type, value) {
      return {
        'selected': this.isOptionSelected(type, value)
      }
    },

    fetchAIRecommendations() {
      uni.request({
        url: `${BASE_URL}/api/ai-recommend`,
        method: 'POST',
        data: {
          preferences: this.preferences
        },
        success: (res) => {
          this.recommendedDishes = res.data?.dishes || this.recommendedDishes;
        },
        fail: (err) => {
          console.error('Error fetching AI recommendations:', err);
          // 保持使用默认推荐
        }
      });
    },

    toggleDishSelection(dishId) {
      if (this.selectedDishes.includes(dishId)) {
        this.selectedDishes = this.selectedDishes.filter(id => id !== dishId);
      } else {
        this.selectedDishes.push(dishId);
      }
    },

    // 检查选项是否被选中
    isOptionSelected(type, value) {
      const group = this.preferenceGroups.find(g => g.type === type);
      if (!group) return false; // 增加错误处理
      
      if (group.isMultiple) {
        return this.preferences[type]?.includes(value) || false;
      } else {
        return this.preferences[type] === value;
      }
    },

    // 处理选项选择
    handleOptionSelect(type, value) {
      const group = this.preferenceGroups.find(g => g.type === type);
      if (!group) return; // 增加错误处理

      if (group.isMultiple) {
        // 多选项
        if (!this.preferences[type]) {
          this.preferences[type] = []; // 初始化数组
        }

        if (this.preferences[type].includes(value)) {
          this.preferences[type] = this.preferences[type].filter(v => v !== value);
        } else {
          this.preferences[type].push(value);
        }
      } else {
        // 单选项
        this.preferences[type] = value;
      }
      // 更新推荐
      this.fetchAIRecommendations();
    },

    refreshRecommendations() {
      this.fetchAIRecommendations();
    },

    // 加入购物车方法
    addToCart() {
      if (this.selectedDishes.length === 0) {
        uni.showToast({
          title: '请选择菜品',
          icon: 'none'
        });
        return;
      }

      uni.request({
        url: `${BASE_URL}/api/cart/add`,
        method: 'POST',
        data: {
          dishIds: this.selectedDishes
        },
        success: (res) => {
          if (res.data?.success) {
            uni.showToast({
              title: '添加购物车成功',
              icon: 'success'
            });

            // 跳转到菜单页面
            uni.navigateTo({
              url: '/pages/menu/menu'
            });
          } else {
            uni.showToast({
              title: '添加购物车失败',
              icon: 'none'
            });
          }
        },
        fail: (err) => {
          console.error('Error adding to cart:', err);
          uni.showToast({
            title: '网络错误，请重试',
            icon: 'none'
          });
        }
      });
    },

    resetSelection() {
      this.selectedDishes = [];
    }
  }
}
</script>

<style scoped>
/* 顶部广告横幅 */
.banner {
  position: relative;
  height: 80px;
  background-image: url('https://placehold.co/750x200?text=广告横幅');
  background-size: cover;
  background-position: center;
  color: white;
  padding: 10px 20px;
  box-sizing: border-box;
}

.discount {
  font-size: 18px;
  font-weight: bold;
}

.time {
  position: absolute;
  top: 10px;
  left: 20px;
}

.save-money {
  position: absolute;
  bottom: 10px;
  left: 20px;
  font-size: 14px;
}

/* 用户信息 */
.user-info {
  display: flex;
  align-items: flex-start;
  padding: 20px;
  background-color: #fff;
  border-radius: 15px;
  margin: -20px 20px 20px;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
}

.user-info image {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  margin-right: 15px;
  border: 2px solid #ffc107;
}

.user-details {
  flex: 1;
}

.greeting {
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.vip-level {
  font-size: 14px;
  color: #ff9500;
  margin-top: 5px;
  display: block;
}

progress {
  width: 100%;
  height: 6px;
  margin-top: 10px;
  border-radius: 3px;
}

.progress-text {
  font-size: 12px;
  color: #666;
  text-align: right;
  margin-top: 2px;
  display: block;
}

.balance-info {
  display: flex;
  justify-content: space-between;
  margin-top: 15px;
  font-size: 14px;
  color: #333;
}

/* AI推荐菜品区域 */
.ai-recommendation {
  background-color: #fff;
  border-radius: 15px;
  padding: 20px;
  margin: 0 20px 15px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.section-header image {
  width: 24px;
  height: 24px;
  margin-right: 10px;
}

.section-header text {
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.refresh-btn {
  display: flex;
  align-items: center;
  font-size: 14px;
  color: #666;
}

.refresh-btn image {
  width: 16px;
  height: 16px;
  margin-right: 5px;
}

/* 菜品网格 */
.dish-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 15px;
}

.dish-item {
  position: relative;
  background-color: #f9f9f9;
  border-radius: 10px;
  overflow: hidden;
  padding: 10px;
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.05);
  transition: all 0.3s ease;
}

.dish-item.selected {
  border: 2px solid #ff9500;
  background-color: rgba(255, 149, 0, 0.1);
}

.dish-checkbox {
  position: absolute;
  top: 5px;
  right: 5px;
  width: 20px;
  height: 20px;
  background-color: rgba(255, 255, 255, 0.8);
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 10;
}

.dish-checkbox image {
  width: 14px;
  height: 14px;
}

.dish-image {
  width: 100%;
  height: 80px;
  border-radius: 8px;
  margin-bottom: 8px;
}

.dish-name {
  font-size: 14px;
  font-weight: bold;
  color: #333;
  display: block;
  margin-bottom: 5px;
}

.dish-price {
  font-size: 13px;
  color: #ff9500;
  display: block;
}

/* 偏好选择区域 */
.preferences-section {
  background-color: #fff;
  border-radius: 15px;
  padding: 20px;
  margin: 0 20px 15px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.preference-options {
  padding-top: 10px;
}

.preference-group {
  margin-bottom: 15px;
}

.preference-title {
  font-size: 14px;
  font-weight: bold;
  color: #333;
  margin-bottom: 10px;
  display: block;
}

.option-group {
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.preference-option {
  padding: 6px 12px;
  background-color: #f0f0f0;
  border-radius: 20px;
  font-size: 13px;
  color: #666;
}

.preference-option.selected {
  background-color: #ff9500;
  color: #fff;
}

/* 底部操作按钮 */
.action-buttons {
  display: flex;
  justify-content: space-between;
  padding: 0 20px 80px;
  margin-top: 20px;
}

.btn {
  width: 45%;
  height: 45px;
  border-radius: 22px;
  font-size: 16px;
  font-weight: bold;
  display: flex;
  justify-content: center;
  align-items: center;
}

.reset-btn {
  background-color: #fff;
  color: #333;
  border: 1px solid #ddd;
}

.confirm-btn {
  background-color: #000;
  color: #fff;
  border: none;
}

/* 堂食和自取选项 - 现在不使用但保留样式 */
.options {
  display: flex;
  justify-content: space-around;
  padding: 0 20px;
  margin-bottom: 30px;
}

.option {
  text-align: center;
  width: 140px;
}

.option image {
  width: 80px;
  height: 80px;
  margin-bottom: 10px;
}

.option-title {
  font-size: 18px;
  font-weight: bold;
  color: #333;
  display: block;
}

.option-subtitle {
  font-size: 14px;
  color: #999;
  display: block;
  margin-top: 5px;
}

.footer {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  display: flex;
  justify-content: space-around;
  background-color: #fff;
  padding: 10px 0;
  box-shadow: 0 -2px 5px rgba(0, 0, 0, 0.1);
}

.footer view {
  cursor: pointer;
}
</style>