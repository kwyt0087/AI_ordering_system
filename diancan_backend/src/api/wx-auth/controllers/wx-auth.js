module.exports = {

  getUserInfo: async (ctx, next) => {
    // console.log('Controller: Request body:', ctx.request.body);
    try {
      const code = ctx.request.body?.code;
      // console.log('Controller: Extracted code:', code);
      if (!code) {
        throw new Error('缺少 code 参数');
      }
      const result = await strapi.services['api::wx-auth.wx-auth'].getUserInfo({ code });
      ctx.body = result;
    } catch (error) {
      console.error('Controller: Error:', error.message);
      ctx.badRequest(error.message);
    }
  },

}