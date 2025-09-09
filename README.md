
diancan_backend - 基于Strapi的后端管理系统
diancan_frontend - 基于uni-app的前端应用
llm_backend - 基于FastAPI的AI推荐后端服务

llm后端
 Redis存储会话信息（用户历史、偏好、已选菜品）
 LangChain + VectorStore (FAISS) 做菜品检索
**Strapi数据库集成**，动态获取菜品数据
**用户历史点餐记录跨会话持久化**
**菜品热度统计和推荐**
集成DeepSeek LLM生成结构化推荐

strapi后端
基于 Strapi 构建的无头 CMS 解决方案
微信用户认证服务模块，处理微信小程序用户的登录认证流程，为后续的用户身份识别、权限控制、订单管理等功能提供基础支持
- 餐厅和菜单数据
- 订单管理系统
- 用户认证和权限
- 促销和公告的内容管理
- 前端应用的 API 端点

基于uni-app开发的小程序前端
- 首页（AI推荐、用户信息展示）
- 菜单浏览（分类展示、推荐菜品）
- 购物车管理
- 订单管理
- 个人中心