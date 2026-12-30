const { KEY, ADDRESS, TO, NODE, step, finish } = require('./lib.cjs');

(async () => {
  const SunWeb = await step('load', () => require(process.env.PACKAGE));
  const library = require('tronweb');
  const TronWeb = library.TronWeb ?? library;
  const make = () => new TronWeb({ fullHost: NODE, privateKey: KEY });
  const client = await step('new client', () => new (SunWeb.default ?? SunWeb)(make(), make(), TO, TO, '41' + '00'.repeat(31)));
  const transfer = await step('build TRX transfer', () => client.sidechain.transactionBuilder.sendTrx(TO, 1000, ADDRESS));
  await step('sign for the side chain', () => client.sign(transfer, KEY));
  await step('sign for the main chain', async () => client.mainchain.trx.sign(await client.mainchain.transactionBuilder.sendTrx(TO, 1000, ADDRESS), KEY));
  finish();
})();
