<template>
  <view class="profile">
    <!-- 顶部广告横幅 -->
    <view class="banner">
      <text class="banner-title">超爽星期三</text>
      <text class="banner-subtitle">四店同享</text>
      <text class="banner-discount">会员折扣优惠</text>
    </view>

    <!-- 用户信息 -->
    <view class="user-info">
      <image :src="userInfo.avatarUrl || 'https://placehold.co/80x80?text=头像'" class="avatar" mode="aspectFill"></image>
      <view class="user-details">
        <text class="user-greeting">亲爱的{{ userInfo.name || '用户' }}</text>
        <text class="user-vip">VIP·{{ userInfo.vipLevel }}</text>
        <image src="/static/icons/qrcode.svg" mode="aspectFit"></image>
      </view>
    </view>

    <!-- 会员进度 -->
    <view class="vip-progress">
      <text>当前已消费{{ consumptionAmount }}元，再消费{{ upgradeAmount }}元，升级为白银...</text>
    </view>

    <!-- 账户信息 -->
    <view class="account-info">
      <view class="info-item">
        <text class="info-label">优惠券</text>
        <text class="info-value">{{ userInfo.coupons }}</text>
      </view>
      <view class="info-item">
        <text class="info-label">余额</text>
        <text class="info-value">{{ userInfo.balance }}</text>
      </view>
      <view class="info-item">
        <text class="info-label">积分</text>
        <text class="info-value">{{ userInfo.points }}</text>
      </view>
    </view>

    <!-- 功能菜单 -->
    <view class="function-menu">
      <view class="menuItem" @click="navigateTo('orders')">
        <image src="/static/icons/orders.svg" mode="aspectFit"></image>
        <text>订单</text>
      </view>
      <view class="menuItem" @click="navigateTo('privacy')">
        <image src="/static/icons/privacy.svg" mode="aspectFit"></image>
        <text>隐私设置</text>
      </view>
      <view class="menuItem" @click="navigateTo('account')">
        <image src="/static/icons/account.svg" mode="aspectFit"></image>
        <text>账号绑定管理</text>
      </view>
      <view class="menuItem" @click="navigateTo('recharge')">
        <image src="/static/icons/recharge.svg" mode="aspectFit"></image>
        <text>充值</text>
      </view>
    </view>

    <!-- 底部导航栏 -->
    <FooterNav />
  </view>
</template>

<script>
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
      userInfo: {
        avatarUrl: '',
        name: '',
        vipLevel: '',
        points: 0,
        balance: 0,
        coupons: ''
      },
      isLoggedIn: false,
      consumptionAmount: 0,
      upgradeAmount: 0
    };
  },
  async created() {
    // 检查是否已经登录
    const storedUserInfo = uni.getStorageSync('userInfo');
    if (storedUserInfo) {
      this.userInfo = JSON.parse(storedUserInfo);
      this.isLoggedIn = true;
      this.loadUserDetails();
    } else {
      // 如果没有存储的用户信息，尝试登录
      this.login();
    }
  },
  methods: {
    login() {
      uni.login({
        success: res => {
          console.log(res.code,'code');
          
          // 发送res.code到后台换取openid
          uni.request({
            url: `${BASE_URL}/api/getUserInfo`,
            method: 'post',
            data: {
              code: res.code,
            },
            success: (res) => {
              // 这里是后端处理后，返回的信息
              console.log('用户信息:', res.data);
              if (res.data.openid) {
                uni.setStorageSync('openid', res.data.openid);
                if (res.data.userInfo) {
                  this.userInfo = {
                    avatarUrl: res.data.userInfo.avatarUrl || 'https://placehold.co/80x80?text=头像',
                    name: res.data.userInfo.nickname || '',
                    vipLevel: res.data.userInfo.vipLevel || '青铜',
                    points: res.data.userInfo.points || 0,
                    balance: res.data.userInfo.balance || 0,
                    coupons: res.data.userInfo.coupons || '0'
                  };
                  this.isLoggedIn = true;
                  uni.setStorageSync('userInfo', JSON.stringify(this.userInfo));
                  this.loadUserDetails();
                }
              }
            },
            fail: (err) => {
              console.error('获取用户信息失败:', err);
            }
          });
        }
      })
    },
    getUserProfile() {
      const openid = uni.getStorageSync('openid');
      if (!openid) {
        uni.showToast({
          title: '请先登录',
          icon: 'none'
        });
        return;
      }
      
      uni.getUserProfile({
        desc: '用于完善用户资料',
        success: (userProfileRes) => {
          console.log('用户 profile 信息:', userProfileRes.userInfo);
          // 获取用户信息后调用后端API更新
          uni.request({
            url: `${BASE_URL}/api/getUserInfo`,
            method: 'post',
            data: {
              code: '', // 这里不需要code，因为已经登录过
              openid: openid,
              nickname: userProfileRes.userInfo.nickName,
              avatarUrl: userProfileRes.userInfo.avatarUrl
            },
            success: (res) => {
              console.log('更新用户信息成功:', res.data);
              if (res.data.userInfo) {
                // 更新本地用户信息
                this.userInfo = {
                  avatarUrl: userProfileRes.userInfo.avatarUrl || 'https://placehold.co/80x80?text=头像',
                  name: userProfileRes.userInfo.nickName || '',
                  vipLevel: res.data.userInfo.vipLevel || '青铜',
                  points: res.data.userInfo.points || 0,
                  balance: res.data.userInfo.balance || 0,
                  coupons: res.data.userInfo.coupons || '0'
                };
                uni.setStorageSync('userInfo', JSON.stringify(this.userInfo));
                this.loadUserDetails();
              }
            },
            fail: (err) => {
              console.error('更新用户信息失败:', err);
            }
          });
        },
        fail: (err) => {
          console.error('获取用户 profile 失败:', err);
        }
      });
    },
    async loadUserDetails() {
      // 这里可以添加加载用户详细信息的逻辑，比如消费金额等
      // 示例：假设我们从另一个API获取消费信息
      try {
        const res = await uni.request({
          url: `${BASE_URL}/getUserConsumption`,
          method: 'get',
          data: {
            openid: uni.getStorageSync('openid')
          }
        });
        if (res.data) {
          this.consumptionAmount = res.data.consumptionAmount ;
          this.upgradeAmount = res.data.upgradeAmount;
        }
      } catch (err) {
        console.error('获取用户消费信息失败:', err);
      }
    },
    navigateTo(page) {
      uni.navigateTo({
        url: `/${page}`
      });
    }
  }
}
</script>

<style scoped>
/* 顶部广告横幅 */
.banner {
  height: 120px;
  background-image: url('https://placehold.co/750x300?text=会员优惠');
  background-size: cover;
  background-position: center;
  color: white;
  padding: 20px;
  position: relative;
}

.banner-title {
  font-size: 28px;
  font-weight: bold;
  display: block;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
}

.banner-subtitle {
  font-size: 20px;
  display: block;
  margin-top: 5px;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
}

.banner-discount {
  font-size: 22px;
  font-weight: bold;
  display: block;
  margin-top: 5px;
  text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
}

/* 用户信息 */
.user-info {
  display: flex;
  align-items: center;
  padding: 20px;
  background-color: #fff;
  border-radius: 15px;
  margin: -30px 20px 20px;
  box-shadow: 0 4px 10px rgba(0, 0, 0, 0.1);
  position: relative;
}

.avatar {
  width: 80px;
  height: 80px;
  border-radius: 50%;
  border: 2px solid #FFC107;
  margin-right: 15px;
}

.user-details {
  flex: 1;
}

.user-greeting {
  font-size: 16px;
  color: #333;
  display: block;
}

.user-vip {
  font-size: 14px;
  color: #FF9500;
  display: block;
  margin-top: 5px;
}

.user-info image:last-child {
  width: 40px;
  height: 40px;
  position: absolute;
  right: 20px;
  top: 50%;
  transform: translateY(-50%);
}

/* 会员进度 */
.vip-progress {
  padding: 0 20px;
  margin-bottom: 20px;
}

.vip-progress text {
  font-size: 14px;
  color: #666;
}

/* 账户信息 */
.account-info {
  display: flex;
  justify-content: space-around;
  padding: 20px;
  background-color: #fff;
  border-radius: 15px;
  margin: 0 20px 20px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.info-item {
  text-align: center;
}

.info-label {
  font-size: 14px;
  color: #666;
  display: block;
  margin-bottom: 5px;
}

.info-value {
  font-size: 24px;
  font-weight: bold;
  color: #333;
}

/* 功能菜单 */
.function-menu {
  display: flex;
  flex-wrap: wrap;
  padding: 0 20px;
  margin-bottom: 80px;
}

.menuItem {
  width: 50%;
  padding: 20px 15px;
  box-sizing: border-box;
  display: flex;
  align-items: center;
  background-color: #fff;
  border-radius: 15px;
  margin-bottom: 15px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.05);
}

.menuItem image {
  width: 24px;
  height: 24px;
  margin-right: 15px;
}

.menuItem text {
  font-size: 16px;
  color: #333;
}
</style>