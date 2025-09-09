
module.exports = {
  routes: [
    {
      method: 'POST',
      path: '/getUserInfo',
      handler: 'wx-auth.getUserInfo',
      config: {
        auth: false,
        policies: [],
      },
    }
  ]
}