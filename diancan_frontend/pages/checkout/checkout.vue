<template>
  <view class="checkout">
    <!-- 顶部导航 -->
    <view class="top-nav">
      <image src="/static/icons/back.svg" mode="aspectFit" @click="goBack"></image>
      <text class="nav-title">结算</text>
      <image src="/static/icons/more.svg" mode="aspectFit"></image>
    </view>

    <!-- 店铺信息 -->
    <view class="restaurant-info">
      <view class="restaurant-name-container">
        <text class="restaurant-name">SHUANG&BBQ</text>
        <image src="/static/icons/arrow-right.svg" mode="aspectFit" class="arrow-icon"></image>
      </view>
      <text class="restaurant-address">江汉区经济开发区发展二路2号爱帝集团</text>
      <view class="restaurant-distance">
        <image src="/static/icons/location.svg" mode="aspectFit"></image>
        <text>距离您10.6km</text>
      </view>
    </view>

    <!-- 订单信息 -->
    <view class="order-info">
      <!-- 预留电话 -->
      <view class="info-item">
        <text class="info-label">预留电话</text>
        <view class="info-input">
          <input type="number" placeholder="请输入手机号码" v-model="phoneNumber"/>
          <!-- <text class="auto-fill" @click="autoFillPhone">自动填写</text> -->
        </view>
      </view>

      <!-- 取餐时间 -->
      <view class="info-item">
        <text class="info-label">取餐时间</text>
        <view class="info-value" @click="selectPickupTime">
          <text class="pickup-time-text">{{ pickupTime }}</text>
          <image src="/static/icons/arrow-right.svg" mode="aspectFit"></image>
        </view>
      </view>

      <!-- 用餐方式 -->
      <view class="info-item">
        <text class="info-label">用餐方式</text>
        <view class="dining-options">
          <view class="option-item" :class="{ 'active': diningOption === 'inStore' }" @click="selectDiningOption('inStore')">
            <view class="radio"></view>
            <text>店内就餐</text>
          </view>
          <view class="option-item" :class="{ 'active': diningOption === 'takeAway' }" @click="selectDiningOption('takeAway')">
            <view class="radio"></view>
            <text>打包带走</text>
          </view>
        </view>
      </view>
    </view>

    <!-- 商品列表 -->
    <view class="section">
      <view class="section-title">
        <text>商品</text>
      </view>
      <view class="product-list">
        <view class="product-item" v-for="item in cartItems" :key="item.id">
          <image :src="item.image || 'https://placehold.co/200x200?text=菜品'" mode="aspectFit"></image>
          <view class="product-details">
            <text class="product-name">{{ item.name }}</text>
            <text class="product-price">{{ item.price }}</text>
          </view>
          <text class="product-quantity">x{{ item.quantity }}</text>
        </view>
      </view>

      <!-- 会员信息 -->
      <view class="member-info">
        <text>会员</text>
        <text class="vip-tag">VIP</text>
      </view>

      <!-- 小计 -->
      <view class="subtotal">
        <text>小计</text>
        <text class="subtotal-price">{{ calculateSubtotal() }}</text>
      </view>
    </view>

    <!-- 支付方式 -->
    <view class="section">
      <view class="section-title">
        <text>余额支付</text>
      </view>
      <view class="payment-option" :class="{ 'active': paymentMethod === 'balance' }" @click="selectPaymentMethod('balance')">
        <view class="radio"></view>
        <text>总余额¥{{ totalBalance }}, 本单可用¥{{ availableBalance }}</text>
      </view>
    </view>

    <!-- 储值优惠 -->
    <!-- <view class="section">
      <view class="section-title">
        <text>最优惠</text>
      </view>
      <view class="recharge-options">
        <view class="recharge-item" :class="{ 'active': selectedRechargeAmount === 500 }" @click="selectRechargeAmount(500)">
          <text class="amount">¥500</text>
          <text class="bonus">送积分500</text>
        </view>
        <view class="recharge-item" :class="{ 'active': selectedRechargeAmount === 2000 }" @click="selectRechargeAmount(2000)">
          <text class="amount">¥2000</text>
          <text class="bonus">送积分4000</text>
        </view>
        <view class="recharge-item" :class="{ 'active': selectedRechargeAmount === 5000 }" @click="selectRechargeAmount(5000)">
          <text class="amount">¥5000</text>
          <text class="bonus">送积分12000</text>
        </view>
      </view>
      <text class="agreement">充值即代表同意《储值协议》</text>
    </view> -->

    <!-- 备注 -->
    <view class="section">
      <view class="info-item">
        <text class="info-label">备注</text>
        <view class="info-value" @click="inputRemark">
          <text>{{ remark || '请输入备注' }}</text>
          <image src="/static/icons/arrow-right.svg" mode="aspectFit"></image>
        </view>
      </view>
    </view>

    <!-- 结算 -->
    <view class="checkout-bar">
      <view class="total">
        <text>合计</text>
        <text class="total-price">{{ calculateTotal() }}</text>
      </view>
      <button class="pay-btn" @click="submitOrder">提交订单</button>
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
import { BASE_URL } from '@/config.js';

export default {
  components: {
    FooterNav
  },
  data() {
    return {
      phoneNumber: '',
      pickupTime: '立即取餐',
      diningOption: 'inStore', // 'inStore' 或 'takeAway'
      paymentMethod: 'balance',
      totalBalance: 0,
      availableBalance: 0,
      selectedRechargeAmount: 0,
      remark: '',
      cartItems: []
    };
  },
  async created() {
    try {
      // 获取购物车数据
      const cartData = uni.getStorageSync('cartData');
      if (cartData && cartData.items) {
        this.cartItems = cartData.items;
      } else {
        // 如果购物车为空，跳回菜单页面
        uni.showToast({
          title: '购物车为空，请先添加商品',
          icon: 'none',
          duration: 2000
        });
        setTimeout(() => {
          uni.navigateBack();
        }, 2000);
      }

      // 获取用户余额
      const balanceRes = await axios.get(`${BASE_URL}/api/user/balance`);
      this.totalBalance = balanceRes.data.total;
      this.availableBalance = balanceRes.data.available;
    } catch (error) {
      console.error('Error fetching checkout data:', error);
    }
  },

  methods: {
    goBack() {
      uni.navigateBack();
    },
    autoFillPhone() {
      // 自动填写手机号逻辑
      this.phoneNumber = ''; // 示例数据
    },
    // 选择取餐时间
    selectPickupTime() {
      // 预设的取餐时间选项
      const pickupOptions = [
        '立即取餐',
        '30分钟后',
        '1小时后',
        '1.5小时后',
        '2小时后'
      ];

      // 显示操作菜单选择取餐时间
      uni.showActionSheet({
        itemList: pickupOptions,
        success: (res) => {
          // 更新取餐时间
          this.pickupTime = pickupOptions[res.tapIndex];
          uni.showToast({
            title: `已选择${this.pickupTime}取餐`,
            icon: 'success',
            duration: 1500
          });
        },
        fail: (err) => {
          console.error('选择取餐时间失败:', err);
        }
      });
    },

    selectDiningOption(option) {
      this.diningOption = option;
    },
    selectPaymentMethod(method) {
      this.paymentMethod = method;
    },
    selectRechargeAmount(amount) {
      this.selectedRechargeAmount = amount;
    },
    // 输入备注
    inputRemark() {
      uni.showModal({
        title: '订单备注',
        editable: true,
        placeholderText: '请输入备注信息（如菜品要求、餐具数量等）',
        value: this.remark || '',
        success: (res) => {
          if (res.confirm) {
            // 更新备注
            this.remark = res.content;
            uni.showToast({
              title: '备注已保存',
              icon: 'success',
              duration: 1500
            });
          }
        },
        fail: (err) => {
          console.error('输入备注失败:', err);
        }
      });
    },

    calculateSubtotal() {
      let subtotal = 0;
      this.cartItems.forEach(item => {
        const price = parseFloat(item.price.replace('¥', ''));
        subtotal += price * item.quantity;
      });
      return `¥${subtotal}`;
    },
    calculateTotal() {
      // 计算总金额，这里简单地使用小计金额
      return this.calculateSubtotal();
    },
    async submitOrder() {
      // 验证表单
      if (!this.phoneNumber) {
        uni.showToast({
          title: '请输入预留电话',
          icon: 'none'
        });
        return;
      }

      try {
        // 准备订单数据
        const orderData = {
          phoneNumber: this.phoneNumber,
          pickupTime: this.pickupTime,
          diningOption: this.diningOption,
          paymentMethod: this.paymentMethod,
          remark: this.remark,
          items: this.cartItems.map(item => ({
            id: item.id,
            name: item.name,
            price: item.price,
            quantity: item.quantity
          })),
          totalAmount: this.calculateSubtotal().replace('¥', ''),
          selectedRechargeAmount: this.selectedRechargeAmount
        };

        // 显示加载中提示
        uni.showLoading({
          title: '提交订单中...'
        });

        // 提交订单
        const response = await axios.post(`${BASE_URL}/api/orders`, orderData);

        // 隐藏加载提示
        uni.hideLoading();

        if (response.data.success) {
          // 订单提交成功
          // 清空购物车
          uni.removeStorageSync('cartData');

          // 跳转到支付结果页
        //  uni.navigateTo({
        //     url: '/pages/payment-result/payment-result?orderId=' + response.data.orderId
        //  });
        // 显示订单提交成功提示
          uni.showToast({
            title: '订单提交成功',
            icon: 'success',
            duration: 2000
          });

          // 2秒后跳转到订单页
          setTimeout(() => {
            uni.navigateTo({
              url: '/pages/orders/orders'
            });
          }, 2000);
        } else {
          uni.showToast({
            title: response.data.message || '订单提交失败',
            icon: 'none'
          });
        }
      } catch (error) {
        // 隐藏加载提示
        uni.hideLoading();

        console.error('Error submitting order:', error);
        uni.showToast({
          title: '网络错误，请重试',
          icon: 'none'
        });
      }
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

.top-nav image {
  width: 24px;
  height: 24px;
}

.nav-title {
  font-size: 18px;
  font-weight: bold;
}

/* 店铺信息 */
.restaurant-info {
  padding: 20px;
  margin-top: 70px;
  background-color: #fff;
  border-bottom: 1px solid #F2F2F2;
}

.restaurant-name-container {
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.restaurant-name {
  font-size: 18px;
  font-weight: bold;
  color: #333;
}

.arrow-icon {
  width: 16px;
  height: 16px;
}

.restaurant-address {
  font-size: 14px;
  color: #666;
  display: block;
  margin-top: 5px;
}

.restaurant-distance {
  display: flex;
  align-items: center;
  margin-top: 10px;
}

.restaurant-distance image {
  width: 16px;
  height: 16px;
  margin-right: 5px;
}

.restaurant-distance text {
  font-size: 14px;
  color: #999;
}

/* 订单信息 */
.order-info {
  background-color: #fff;
  padding: 20px;
  border-bottom: 1px solid #F2F2F2;
}

.info-item {
  display: flex;
  margin-bottom: 20px;
}

.info-label {
  width: 100px;
  font-size: 16px;
  color: #333;
}

.info-input {
  flex: 1;
  position: relative;
}

.info-input input {
  width: 100%;
  height: 35px;
  border: 1px solid #E5E5E5;
  border-radius: 5px;
  padding: 0 10px;
  font-size: 14px;
}

.auto-fill {
  position: absolute;
  right: 10px;
  top: 50%;
  transform: translateY(-50%);
  font-size: 14px;
  color: #FF9500;
}

.info-value {
  flex: 1;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.info-value text {
  font-size: 16px;
  color: #333;
}

.pickup-time-text {
  color: #FF9500;
  font-weight: bold;
}

.info-value image {
  width: 16px;
  height: 16px;
}

.dining-options {
  flex: 1;
  display: flex;
}

.option-item {
  display: flex;
  align-items: center;
  margin-right: 30px;
}

.radio {
  width: 20px;
  height: 20px;
  border: 1px solid #E5E5E5;
  border-radius: 50%;
  margin-right: 10px;
  position: relative;
}

.option-item.active .radio {
  border-color: #FF9500;
  background-color: #FFF5E6;
}

.option-item.active .radio::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 10px;
  height: 10px;
  background-color: #FF9500;
  border-radius: 50%;
  background-image: url('/static/icons/check.svg');
  background-size: cover;
  background-repeat: no-repeat;
  background-position: center;
}

/* 分区 */
.section {
  background-color: #fff;
  margin-top: 15px;
  padding: 20px;
}

.section-title {
  font-size: 18px;
  font-weight: bold;
  color: #333;
  margin-bottom: 15px;
}

/* 商品列表 */
.product-list {
  margin-bottom: 20px;
}

.product-item {
  display: flex;
  margin-bottom: 15px;
}

.product-item image {
  width: 80px;
  height: 80px;
  border-radius: 0;
}

.product-details {
  flex: 1;
  margin-left: 15px;
}

.product-name {
  font-size: 16px;
  color: #333;
  display: block;
}

.product-price {
  font-size: 16px;
  color: #FF3B30;
  font-weight: bold;
  margin-top: 10px;
  display: block;
}

.product-quantity {
  font-size: 16px;
  color: #333;
  align-self: flex-end;
}

/* 会员信息 */
.member-info {
  display: flex;
  justify-content: space-between;
  padding: 15px 0;
  border-top: 1px solid #F2F2F2;
  border-bottom: 1px solid #F2F2F2;
}

.vip-tag {
  background-color: #FF9500;
  color: #fff;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 12px;
}

/* 小计 */
.subtotal {
  display: flex;
  justify-content: space-between;
  margin-top: 15px;
  font-size: 16px;
}

.subtotal-price {
  font-weight: bold;
}

/* 支付方式 */
.payment-option {
  display: flex;
  align-items: center;
  padding: 15px 0;
  border-bottom: 1px solid #F2F2F2;
}

.payment-option .radio {
  margin-right: 15px;
}

.payment-option.active .radio {
  border-color: #FF9500;
  background-color: #FFF5E6;
}

.payment-option.active .radio::after {
  content: '';
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 10px;
  height: 10px;
  background-color: #FF9500;
  border-radius: 50%;
}

/* 储值优惠 */
.recharge-options {
  display: flex;
  justify-content: space-between;
  margin-bottom: 15px;
}

.recharge-item {
  width: 30%;
  padding: 15px 0;
  background-color: #F5F5F5;
  border-radius: 10px;
  text-align: center;
}

.recharge-item.active {
  background-color: #FFF5E6;
  border: 2px solid #FF9500;
}

.amount {
  font-size: 18px;
  font-weight: bold;
  color: #333;
  display: block;
}

.bonus {
  font-size: 12px;
  color: #666;
  display: block;
  margin-top: 5px;
}

.agreement {
  font-size: 12px;
  color: #999;
  text-align: center;
}

/* 结算栏 */
.checkout-bar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background-color: #fff;
  position: fixed;
  bottom: 60px;
  left: 0;
  right: 0;
  box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.1);
}

.total {
  display: flex;
  align-items: baseline;
}

.total text {
  font-size: 16px;
  color: #333;
}

.total-price {
  font-size: 24px;
  font-weight: bold;
  color: #FF3B30;
  margin-left: 10px;
}

.pay-btn {
  background-color: #FF9500;
  color: #fff;
  border: none;
  padding: 12px 35px;
  border-radius: 30px;
  font-size: 18px;
  font-weight: bold;
}
</style>