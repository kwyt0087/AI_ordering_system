const axios = require('axios');

/**
 * wx-auth service
 */

module.exports = {

  getUserInfo: async (data) => {
    const { code } = data;
    console.log(code,'code');
    
    if (!code) {
      throw new Error('缺少 code 参数');
    }

    // const appid = process.env.WX_APPID;
    const appid = 'wxe11e20f38c27a297'	;
    // const secret = process.env.WX_SECRET;
    const secret = '5ed00e5f3535b3ac0ad15f109dca6c0c';

    // 请求微信 API 获取 openid
    const url = `https://api.weixin.qq.com/sns/jscode2session?appid=${appid}&secret=${secret}&js_code=${code}&grant_type=authorization_code`;
    const response = await axios.get(url);
    console.log(response.data,'response.data');
    
    if (response.data.errcode) {
      throw new Error(`获取 openid 失败: ${response.data.errmsg}`);
    }

    const { openid } = response.data;

    // 查询数据库是否已有该 openid
    let existingUser = await strapi.db.query('api::wx-auth.wx-auth').findOne({
      where: { openid },
    });

    if (!existingUser) {
      // 如果用户不存在，创建新用户
      existingUser = await strapi.db.query('api::wx-auth.wx-auth').create({
        data: { openid },
      });
   
      // 创建用户信息
      await strapi.db.query('api::user-info.user-info').create({
        data: {
          openid,
          vipLevel: '青铜',
          points: 0,
          balance: 0,
        },
      });
    }

    // 查询用户信息
    let userInfo = await strapi.db.query('api::user-info.user-info').findOne({
      where: { openid },
    });

    return { openid, userInfo };
  },

}
