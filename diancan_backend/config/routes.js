module.exports = [
  {
    method: 'POST',
    path: '/getUserInfo',
    handler: 'api::wx-auth.wx-auth.getOpenId',
    config: {
      policies: [],
      middlewares: [],
    },
  },
];