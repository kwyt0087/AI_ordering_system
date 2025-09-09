<template>
  <view class="menu">
    <!-- 顶部导航 -->
    <view class="top-nav">
      <text class="nav-title">自取</text>
      <view class="search-box">
        <image src="/static/icons/search.svg" mode="aspectFit"></image>
        <text>搜索</text>
      </view>
      <image src="/static/icons/more.svg" mode="aspectFit"></image>
      <image src="/static/icons/scan.svg" mode="aspectFit"></image>
    </view>

    <!-- 店铺信息 -->
    <view class="restaurant-info">
      <image :src="restaurant.image || 'https://placehold.co/100x100?text=店铺logo'" mode="aspectFit"></image>
      <view class="restaurant-details">
        <text class="restaurant-name">{{ restaurant.name  }}</text>
        <text class="restaurant-subtitle">{{ restaurant.address  }}</text>
        <text class="restaurant-distance">{{ restaurant.description  }}</text>
      </view>
      <view class="restaurant-actions">
        <view class="action-btn" @click="saveRestaurant">
          <image src="/static/icons/star.svg" mode="aspectFit"></image>
          <text>收藏</text>
        </view>
        <view class="action-btn" @click="shareOrder">
          <image src="/static/icons/share.svg" mode="aspectFit"></image>
          <text>拼单</text>
        </view>
      </view>
    </view>

    <!-- 查看门店信息 -->
    <view class="store-info-btn" @click="viewStoreInfo">
      <text>查看门店信息</text>
      <text>详情 ></text>
    </view>

    <!-- 主要内容区 -->
    <view class="main-content">
      <!-- 左侧分类导航 -->
      <view class="category-nav">
        <text
          v-for="category in categories"
          :key="category.id"
          class="category-item"
          :class="{ 'category-active': currentCategory === category.name }"
          @click="switchCategory(category.name,category.id)"
        >{{ category.name }}</text>
      </view>

      <!-- 右侧内容区 -->
      <view class="content-area">
        <!-- 网友推荐 -->
        <view class="section">
          <view class="section-title">
            <image src="/static/icons/hot.svg" mode="aspectFit"></image>
            <text>网友推荐</text>
          </view>
          <view class="recommendations">
            <view v-for="(item, index) in recommendedItems" :key="item.id" class="item">
              <image :src="item.image || `https://placehold.co/200x200?text=菜品${index+1}`" mode="aspectFit"></image>
              <view class="item-details">
                <text class="item-rank">TOP {{ index+1 }}</text>
                <text class="item-name">{{ item.name  }}</text>
                <text class="item-price">{{ item.price }}</text>
                <text class="item-recommends">{{ item.recommends || '22人推荐' }}</text>
              </view>
              <button class="item-btn" @click="selectItem(item)">选规格</button>
            </view>
          </view>
        </view>

        <view class="section">
          <view class="section-title">
            <text>{{ currentCategory }}</text>
          </view>
          <view class="new-items">
            <view v-for="(item, index) in newItems" :key="item.id" class="item">
              <image :src="item.image || `https://placehold.co/200x200?text=新品${index+1}`" mode="aspectFit"></image>
              <view class="item-details">
                <text class="item-name">{{ item.name  }}</text>
                <text class="item-desc">{{ item.desc  }}</text>
                <text class="item-price">{{ item.price }}</text>
              </view>
              <button class="item-btn-add" @click="addItem(item)">+</button>
            </view>
          </view>
        </view>
      </view>
    </view>

    <!-- 优惠助手 -->
    // <view class="discount-helper">
    //   <image src="/static/icons/discount.svg" mode="aspectFit"></image>
    //   <text>优惠助手</text>
    //   <text>0张可用</text>
    // </view>

    <!-- 购物车 -->
    <view class="cart">
      <view class="cart-icon">
        <image src="/static/icons/cart.svg" mode="aspectFit"></image>
        <text class="cart-count">0</text>
      </view>
      <view class="cart-info">
        <text v-if="cartCount === 0">未选购商品</text>
        <text v-else>已选 {{ cartCount }} 件商品，合计 ¥{{ totalPrice.toFixed(2) }}</text>
      </view>
      <button class="checkout-btn" @click="goToCheckout">去结算</button>
    </view>

    <!-- 底部导航栏 -->
    <FooterNav />
  </view>
</template>

<script>
import axios from 'axios';
// 引入 FooterNav 组件
import FooterNav from '@/components/FooterNav.vue';
// 引入配置文件
import { BASE_URL } from '@/config.js'; // 引入配置文件

export default {
  components: {
    FooterNav // 注册 FooterNav 组件
  },
  data() {
    return {
      restaurant: {},
      recommendedItems: [],
      newItems: [],
      categories: [],
      currentCategory: 'news',
      cartItems: [], // 购物车商品列表
      cartCount: 0,  // 购物车商品总数
      totalPrice: 0  // 购物车总价
    };
  },

  async created() {
    try {
      const [restaurantRes, recommendedItemsRes, newItemsRes, categoriesRes] = await Promise.all([
        axios.get(`${BASE_URL}/api/restaurants`), // 使用配置文件中的基础 URL
        axios.get(`${BASE_URL}/api/menuItems?filters[recommended]=true&populate[0]=image`), // 使用配置文件中的基础 URL
        axios.get(`${BASE_URL}/api/menuItems?filters[newItem]=true&populate[0]=image`), // 使用配置文件中的基础 URL
        axios.get(`${BASE_URL}/api/categories`) // 获取分类数据
      ]);

      this.restaurant = restaurantRes.data.data[0];
      this.recommendedItems = recommendedItemsRes.data.data.map(item => ({
        id: item.id,
        name: item.attributes.name,
        price: item.attributes.price,
        image: item.attributes.image.data.attributes.url
      }));
      this.newItems = newItemsRes.data.data.map(item => ({
        id: item.id,
        name: item.attributes.name,
        price: item.attributes.price,
        image: item.attributes.image.data.attributes.url
      }));
      // 处理分类数据
      this.categories = categoriesRes.data.data.map(category => ({
        id: category.id,
        name: category.attributes.name
      }));
      // 设置当前分类为第一个分类
      if (this.categories.length > 0) {
        this.currentCategory = this.categories[0].name;
      }
    } catch (error) {
      console.error('Error fetching data:', error);
    }
  },
  methods: {
      // 切换分类
      async switchCategory(categoryName,categoryId) {
        this.currentCategory = categoryName;
        try {
          const choosedList = await axios.get(`${BASE_URL}/api/menuItems?filters[category][id]=${categoryId}`);
          this.newItems = choosedList.data.data.map(item => ({
            id: item.id,
            name: item.attributes.name,
            price: item.attributes.price,
            image: item.attributes.image?.data?.attributes?.url || ''
          }));
        } catch (error) {
          console.error('Error fetching category items:', error);
          uni.showToast({
            title: '获取分类商品失败',
            icon: 'none'
          });
        }
      },
      
      // 未使用的方法，保留以备扩展
      addToCart(item) {
        console.log('Add to cart:', item);
      },
    // 跳转到结算页面
      goToCheckout() {
      if (this.cartCount === 0) {
        // 购物车为空时提示
        uni.showToast({
          title: '请先添加商品到购物车',
          icon: 'none',
          duration: 2000
        });
        return;
      }
      
      // 将购物车数据存储到本地缓存，以便结算页面获取
      uni.setStorageSync('cartData', {
        items: this.cartItems,
        count: this.cartCount,
        totalPrice: this.totalPrice
      });
      
      // 跳转到结算页面
      uni.navigateTo({
        url: '/pages/checkout/checkout'
      });
    },

    saveRestaurant() {
      console.log('Save restaurant');
    },
    shareOrder() {
      console.log('Share order');
    },
    viewStoreInfo() {
      console.log('View store info');
    },
    selectItem(item) {
      console.log('Select item:', item);
    },
    // 添加商品到购物车
    addItem(item) {
      // 检查商品是否已在购物车中
      const existingItem = this.cartItems.find(cartItem => cartItem.id === item.id);
      
      if (existingItem) {
        // 如果已存在，增加数量
        existingItem.quantity += 1;
      } else {
        // 如果不存在，添加到购物车
        this.cartItems.push({
          ...item,
          quantity: 1
        });
      }
      
      // 更新购物车统计信息
      this.updateCartInfo();
      
      // 显示添加成功提示
      uni.showToast({
        title: '已添加到购物车',
        icon: 'success',
        duration: 1500
      });
    },
    
    // 更新购物车统计信息
    updateCartInfo() {
      this.cartCount = this.cartItems.reduce((total, item) => total + item.quantity, 0);
      this.totalPrice = this.cartItems.reduce((total, item) => total + (item.price * item.quantity), 0);
    },
    
    // 清空购物车
    clearCart() {
      this.cartItems = [];
      this.cartCount = 0;
      this.totalPrice = 0;
    }
  }
}
</script>

<style scoped>
/* 顶部导航 */
.top-nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background-color: #fff;
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.1);
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  z-index: 100;
}

.nav-title {
  font-size: 18px;
  font-weight: bold;
}

.search-box {
  display: flex;
  align-items: center;
  background-color: #F5F5F5;
  padding: 5px 15px;
  border-radius: 20px;
  flex: 1;
  margin: 0 15px;
}

.search-box image {
  width: 16px;
  height: 16px;
  margin-right: 5px;
}

.search-box text {
  font-size: 14px;
  color: #999;
}

.top-nav image {
  width: 24px;
  height: 24px;
}

/* 店铺信息 */
.restaurant-info {
  display: flex;
  padding: 20px;
  margin-top: 70px;
  background-color: #fff;
}

.restaurant-info image {
  width: 100px;
  height: 100px;
  border-radius: 10px;
  margin-right: 15px;
}

.restaurant-details {
  flex: 1;
}

.restaurant-name {
  font-size: 20px;
  font-weight: bold;
  color: #333;
  display: block;
}

.restaurant-subtitle {
  font-size: 14px;
  color: #666;
  display: block;
  margin-top: 5px;
}

.restaurant-distance {
  font-size: 12px;
  color: #999;
  display: block;
  margin-top: 5px;
}

.restaurant-rating {
  font-size: 12px;
  color: #FF9500;
  display: block;
  margin-top: 5px;
  background-color: #FFF5E6;
  padding: 2px 5px;
  border-radius: 3px;
  width: fit-content;
}

.restaurant-actions {
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.action-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  margin-bottom: 10px;
}

.action-btn image {
  width: 24px;
  height: 24px;
  margin-right: 0;
  margin-bottom: 5px;
}

.action-btn text {
  font-size: 12px;
  color: #666;
}

/* 查看门店信息按钮 */
.store-info-btn {
  display: flex;
  justify-content: space-between;
  padding: 15px 20px;
  background-color: #F5F5F5;
  color: #666;
  font-size: 14px;
}

/* 主要内容区 */
.main-content {
  display: flex;
  margin-top: 20px;
}

/* 左侧分类导航 */
.category-nav {
  width: 25%;
  background-color: #F5F5F5;
  height: calc(100vh - 220px);
  overflow-y: auto;
  padding: 15px 0;
}

.category-item {
  display: block;
  padding: 15px 10px;
  text-align: center;
  font-size: 14px;
  color: #666;
  border-left: 3px solid transparent;
}

.category-active {
  color: #000;
  font-weight: bold;
  background-color: #fff;
  border-left: 3px solid #000;
}

/* 右侧内容区 */
.content-area {
  width: 75%;
  padding-left: 15px;
  background-color: #FAFAFA;
  height: calc(100vh - 220px);
  overflow-y: auto;
}

/* 分区标题 */
.section {
  margin-top: 20px;
  background-color: #fff;
  padding: 0 20px 20px;
}

.section-title {
  display: flex;
  align-items: center;
  padding: 15px 0;
  border-bottom: 1px solid #F2F2F2;
}

.section-title image {
  width: 20px;
  height: 20px;
  margin-right: 10px;
}

.section-title text {
  font-size: 18px;
  font-weight: bold;
  color: #333;
}

/* 分类标签 */
.category-tabs {
  display: flex;
  overflow-x: auto;
  padding: 15px 0;
}

.category-tabs text {
  margin-right: 20px;
  font-size: 15px;
  white-space: nowrap;
  padding-bottom: 5px;
}

.tab-active {
  color: #000;
  border-bottom: 2px solid #000;
  font-weight: bold;
}

/* 菜品列表 */
.recommendations, .new-items {
  display: flex;
  flex-wrap: wrap;
  margin-top: 15px;
}

.item {
  width: 50%;
  padding-right: 10px;
  margin-bottom: 20px;
  box-sizing: border-box;
}

.item image {
  width: 100%;
  height: 150px;
  border-radius: 10px;
}

.item-details {
  margin-top: 10px;
}

.item-rank {
  position: absolute;
  top: 10px;
  left: 10px;
  background-color: #FF3B30;
  color: #fff;
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 10px;
}

.item-name {
  font-size: 16px;
  font-weight: bold;
  color: #333;
  display: block;
}

.item-desc {
  font-size: 12px;
  color: #666;
  display: block;
  margin-top: 5px;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}

.item-price {
  font-size: 16px;
  color: #FF3B30;
  font-weight: bold;
  margin-top: 8px;
  display: block;
}

.item-recommends {
  font-size: 12px;
  color: #999;
  margin-top: 3px;
  display: block;
}

.item-btn {
  background-color: #000;
  color: #fff;
  border: none;
  padding: 5px 15px;
  border-radius: 20px;
  font-size: 14px;
  margin-top: 10px;
}

.item-btn-add {
  position: absolute;
  bottom: 10px;
  right: 10px;
  background-color: #000;
  color: #fff;
  border: none;
  width: 30px;
  height: 30px;
  border-radius: 50%;
  font-size: 18px;
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 优惠助手 */
.discount-helper {
  display: flex;
  align-items: center;
  padding: 15px 20px;
  background-color: #FFF5E6;
  margin-top: 20px;
}

.discount-helper image {
  width: 24px;
  height: 24px;
  margin-right: 10px;
}

.discount-helper text:first-of-type {
  font-size: 16px;
  font-weight: bold;
  color: #333;
  margin-right: auto;
}

.discount-helper text:last-of-type {
  font-size: 14px;
  color: #666;
}

/* 购物车 */
.cart {
  display: flex;
  align-items: center;
  background-color: #fff;
  padding: 15px 20px;
  box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.1);
  position: fixed;
  bottom: 60px;
  left: 0;
  right: 0;
}

.cart-icon {
  position: relative;
  margin-right: 15px;
}

.cart-icon image {
  width: 40px;
  height: 40px;
}

.cart-count {
  position: absolute;
  top: -5px;
  right: -5px;
  background-color: #FF3B30;
  color: #fff;
  font-size: 12px;
  width: 18px;
  height: 18px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
}

.cart-info {
  flex: 1;
}

.cart-info text {
  font-size: 14px;
  color: #666;
}

.checkout-btn {
  background-color: #000;
  color: #fff;
  border: none;
  padding: 10px 25px;
  border-radius: 25px;
  font-size: 16px;
}
</style>