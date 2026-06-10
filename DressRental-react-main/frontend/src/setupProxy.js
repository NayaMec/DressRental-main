// eslint-disable-next-line no-undef
const { createProxyMiddleware } = require('http-proxy-middleware');

const apiProxy = createProxyMiddleware({
  // eslint-disable-next-line no-undef
  target: process.env.BACKEND_URL || 'http://localhost:8000'
});

// eslint-disable-next-line no-undef
module.exports = function (app) {
  app.use('/api', apiProxy);
  app.use('/media', apiProxy);
};
