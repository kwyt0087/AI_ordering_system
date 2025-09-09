<template>
  <view class="orders">
    <!-- 顶部导航 -->
    <view class="top-nav">
      <text class="nav-title">订单列表</text>
      <image src="/static/icons/more.png" mode="aspectFit"></image>
      <image src="/static/icons/scan.png" mode="aspectFit"></image>
    </view>

    <!-- 订单列表 -->
    <view class="order-list">
      <!-- 待支付订单 -->
      <view v-for="order in pendingOrders" :key="order.id" class="order-item pending">
        <view class="order-header">
          <view class="order-type">
            <text class="type-tag">自取</text>
            <text class="restaurant-name">{{ order.restaurantName }}</text>
          </view>
          <text class="order-status pending-status">{{ order.status }}</text>
        </view>
        <text class="order-time">{{ order.time }}</text>
        <text class="remaining-time">剩余支付时间: {{ order.remainingTime }}</text>

        <view class="order-products">
          <view v-for="(product, index) in order.products" :key="index" class="product-item">
            <image :src="product.image" mode="aspectFit"></image>
            <text class="product-name">{{ product.name }}</text>
            <text class="product-price">{{ product.price }}</text>
            <text class="product-count" v-if="product.count > 1">x{{ product.count }}</text>
          </view>
        </view>

        <view class="order-details pending-details">
          <text class="order-total">{{ order.totalPrice }}</text>
          <text class="order-quantity">{{ order.quantity }}</text>
        </view>

        <view class="btn-container">
          <button class="pay-btn" @click="payOrder(order)">立即支付</button>
        </view>
      </view>

      <!-- 已完成订单 -->
      <view v-for="order in completedOrders" :key="order.id" class="order-item">
        <view class="order-header">
          <view class="order-type">
            <text class="type-tag">自取</text>
            <text class="restaurant-name">{{ order.restaurantName  }}</text>
          </view>
          <text class="order-status">{{ order.status }}</text>
        </view>
        <text class="order-time">{{ order.time  }}</text>

        <view class="order-products">
          <view v-for="(product, index) in order.products" :key="index" class="product-item">
            <image :src="product.image || 'https://placehold.co/100x100?text=商品'" mode="aspectFit"></image>
            <text class="product-name">{{ product.name  }}</text>
            <text class="product-count" v-if="product.count > 1">x{{ product.count }}</text>
          </view>
        </view>

        <view class="order-details">
          <text class="pickup-number">取餐号: {{ order.pickupNumber  }}</text>
          <text class="order-total">{{ order.totalPrice }}</text>
          <text class="order-quantity">{{ order.quantity }}</text>
        </view>

        <!-- <view class="btn-container">
          <button class="repeat-btn" @click="repeatOrder(order)">再来一单</button>
        </view> -->
      </view>
    </view>

    <!-- 底部导航栏 -->
    <FooterNav />
  </view>
</template>

<script>
import axios from 'axios';
import FooterNav from '@/components/FooterNav.vue';
// 引入配置文件
import { BASE_URL } from '@/config.js'; // 引入配置文件

export default {
  components: {
    FooterNav
  },
  data() {
    return {
      pendingOrders: [
        {
          // id: 'pending1',
          // restaurantName: 'SHUANG&BBQ',
          // status: '待支付',
          // time: '2025-08-01 14:58:08',
          // remainingTime: '04:24',
          // products: [
          //   {
          //     name: '超爽烟熏牛小排',
          //     price: '¥168',
          //     count: 1,
          //     image: 'https://placehold.co/100x100?text=牛小排'
          //   }
          // ],
          // totalPrice: '¥168',
          // quantity: '共1件'
        }
      ],
      completedOrders: []
    };
  },
  async created() {
    try {
      // 获取所有订单
      const response = await axios.get(`${BASE_URL}/api/orders`);
      
      // 处理订单数据，分离待支付和已完成订单
      const allOrders = response.data.data;
      
      // 待支付订单
      this.pendingOrders = allOrders.filter(order => order.attributes.status === 'pending').map(order => ({
        id: order.id,
        restaurantName: order.attributes.restaurant.data.attributes.name,
        status: '待支付',
        time: order.attributes.createdAt,
        remainingTime: '04:24', // 实际应用中可以根据订单创建时间计算
        products: order.attributes.items.map(item => ({
          name: item.name,
          price: `¥${item.price}`,
          count: item.quantity,
          image: item.image || 'https://placehold.co/100x100?text=商品'
        })),
        totalPrice: `¥${order.attributes.totalPrice}`,
        quantity: `共${order.attributes.items.reduce((sum, item) => sum + item.quantity, 0)}件`
      }));
      
      // 已完成订单
      this.completedOrders = allOrders.filter(order => order.attributes.status === 'completed').map(order => ({
        id: order.id,
        restaurantName: order.attributes.restaurant.data.attributes.name,
        status: '已完成',
        time: order.attributes.updatedAt,
        products: order.attributes.items.map(item => ({
          name: item.name,
          count: item.quantity,
          image: item.image || 'https://placehold.co/100x100?text=商品'
        })),
        pickupNumber: order.attributes.pickupNumber || '0016',
        totalPrice: `¥${order.attributes.totalPrice}`,
        quantity: `共${order.attributes.items.reduce((sum, item) => sum + item.quantity, 0)}件`
      }));
    } catch (error) {
      console.error('Error fetching orders:', error);
      uni.showToast({
        title: '获取订单失败',
        icon: 'none'
      });
    }
  },
  methods: {
    repeatOrder(order) {
      console.log('Repeat order:', order);
    },
    payOrder(order) {
      console.log('Pay order:', order);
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

.top-nav image {
  width: 24px;
  height: 24px;
  margin-left: 15px;
}

/* 订单列表 */
.order-list {
  margin-top: 70px;
  padding: 0 20px;
}

.order-item {
  background-color: #fff;
  border-radius: 15px;
  padding: 15px;
  margin-bottom: 15px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.order-type {
  display: flex;
  align-items: center;
}

.type-tag {
  background-color: #FFF5E6;
  color: #FF9500;
  font-size: 12px;
  padding: 2px 8px;
  border-radius: 10px;
  margin-right: 8px;
}

.restaurant-name {
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.order-status {
  font-size: 14px;
  color: #999;
}

.order-time {
  font-size: 12px;
  color: #999;
  display: block;
  margin-bottom: 15px;
}

.order-products {
  display: flex;
  flex-wrap: wrap;
  margin-bottom: 15px;
}

.product-item {
  display: flex;
  align-items: center;
  width: 50%;
  margin-bottom: 10px;
}

.product-item image {
  width: 60px;
  height: 60px;
  border-radius: 10px;
  margin-right: 10px;
}

.product-name {
  font-size: 14px;
  color: #333;
  flex: 1;
}

.product-count {
  font-size: 14px;
  color: #999;
}

.order-details {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
  padding-top: 15px;
  border-top: 1px solid #F5F5F5;
}

.pickup-number {
  font-size: 14px;
  color: #333;
  background-color: #F5F5F5;
  padding: 5px 10px;
  border-radius: 10px;
}

.order-total {
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.order-quantity {
  font-size: 14px;
  color: #999;
}

.repeat-btn {
  background-color: #F5F5F5;
  color: #333;
  border: none;
  padding: 8px 20px;
  border-radius: 20px;
  font-size: 14px;
  width: 100%;
}

/* 待支付订单样式 */
.order-item.pending {
  border: 1px solid #FF9500;
}

.pending-status {
  color: #FF9500;
  font-weight: bold;
}

.remaining-time {
  font-size: 14px;
  color: #FF9500;
  margin-bottom: 15px;
  display: block;
}

.order-details.pending-details {
  border-top: none;
  margin-bottom: 20px;
}

.btn-container {
  display: flex;
  justify-content: flex-end;
  padding-top: 15px;
  margin-bottom: -5px;
}

.pay-btn {
  background-color: #FF9500;
  color: #fff;
  border: none;
  padding: 7px 16px;
  border-radius: 20px;
  font-size: 14px;
  width: auto;
  font-weight: bold;
  display: flex;
  align-items: center;
  justify-content: center;
}

.repeat-btn {
  background-color: #F5F5F5;
  color: #333;
  border: none;
  padding: 7px 16px;
  border-radius: 20px;
  font-size: 14px;
  width: auto;
  display: flex;
  align-items: center;
  justify-content: center;
}
</style>