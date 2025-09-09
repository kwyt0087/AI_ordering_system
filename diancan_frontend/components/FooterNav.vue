<template>
  <view class="footer-nav">
    <view @click="navigateTo('pages/index/index')" :class="currentPage === 'index' ? 'active' : ''">
      <image src="/static/icons/home.svg" mode="aspectFit"></image>
      <text>首页</text>
    </view>
    <view @click="navigateTo('pages/menu/menu')" :class="currentPage === 'menu' ? 'active' : ''">
      <image src="/static/icons/menu.svg" mode="aspectFit"></image>
      <text>点餐</text>
    </view>
    <view @click="navigateTo('pages/orders/orders')" :class="currentPage === 'orders' ? 'active' : ''">
      <image src="/static/icons/orders.svg" mode="aspectFit"></image>
      <text>订单</text>
    </view>
    <view @click="navigateTo('pages/profile/profile')" :class="currentPage === 'profile' ? 'active' : ''">
      <image src="/static/icons/profile.svg" mode="aspectFit"></image>
      <text>个人中心</text>
    </view>
  </view>
</template>

<script>
export default {
  data() {
    return {
      currentPage: ''
    };
  },
  created() {
    // 获取当前页面路径
    const pages = getCurrentPages();
    const currentPage = pages[pages.length - 1];
    const pagePath = currentPage.route;
    // 提取页面名称
    this.currentPage = pagePath.split('/').pop();
  },
  methods: {
    navigateTo(page) {
      uni.navigateTo({
        url: `/${page}`
      });
    }
  }
}
</script>

<style scoped>
.footer-nav {
  position: fixed;
  bottom: 0;
  left: 0;
  right: 0;
  display: flex;
  justify-content: space-around;
  background-color: #fff;
  padding: 10px 0 5px;
  box-shadow: 0 -2px 10px rgba(0, 0, 0, 0.05);
  z-index: 100;
}

.footer-nav view {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 5px 0;
}

.footer-nav view image {
  width: 24px;
  height: 24px;
  margin-bottom: 3px;
}

.footer-nav view text {
  font-size: 12px;
  color: #999;
}

.footer-nav view.active text {
  color: #FF9500;
}

.footer-nav view.active image {
  filter: brightness(0) saturate(100%) invert(73%) sepia(64%) saturate(4168%) hue-rotate(356deg) brightness(101%) contrast(104%);
}
</style>