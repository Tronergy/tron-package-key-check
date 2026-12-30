const { KEY, NODE, step, finish } = require('./lib.cjs');
const fs = require('node:fs');
const { execFile } = require('node:child_process');

(async () => {
  const work = '/tmp/project';
  fs.mkdirSync(`${work}/migrations`, { recursive: true });
  fs.mkdirSync(`${work}/contracts`);
  fs.mkdirSync(`${work}/build/contracts`, { recursive: true });
  fs.writeFileSync(`${work}/tronbox-config.js`, `module.exports = { networks: { development: {
    privateKey: '${KEY}', userFeePercentage: 100, feeLimit: 1e9, fullHost: '${NODE}', network_id: '1' } } };`);
  fs.writeFileSync(`${work}/migrations/1_keys.js`, `module.exports = deployer => { deployer.then(async () => {
    try { await tronWeb.trx.signMessageV2('test'); await tronWeb.trx.sendTransaction('TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t', 1000); console.log('script signed and sent'); }
    catch (error) { console.log('script error', error.message); } }); };`);
  const cli = require.resolve('tronbox/package.json').replace('package.json', require('tronbox/package.json').bin.tronbox);
  for (const words of [['version'], ['migrate', '--network', 'development']]) {
    await step(`tronbox ${words[0]}`, () => new Promise((done, fail) => {
      execFile(process.execPath, [cli, ...words], { cwd: work, timeout: 18000, env: { ...process.env, HOME: '/tmp' } }, (error, out, err) => {
        for (const line of `${out}${err}`.trim().split('\n').slice(-4)) console.log('script says:', line.slice(0, 200));
        return error ? fail(new Error(`exit ${error.code}`)) : done();
      });
    }));
  }
  finish();
})();
