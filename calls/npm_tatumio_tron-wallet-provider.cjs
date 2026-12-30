require('reflect-metadata');
const { KEY, PHRASE, ADDRESS, TO, NODE, step, finish } = require('./lib.cjs');

(async () => {
  const { TronWalletProvider } = await step('load', () => require(process.env.PACKAGE));
  const { TatumSDK, Network } = require('@tatumio/tatum');
  const sdk = await step('init with own node', () => TatumSDK.init({
    network: Network.TRON, configureWalletProviders: [TronWalletProvider],
    rpc: { nodes: [{ url: NODE, type: 0 }] },
  }));
  const wallet = await step('use wallet provider', () => sdk.walletProvider.use(TronWalletProvider));
  await step('own address is right', async () => { const own = await wallet.generateAddressFromPrivateKey(KEY); if (own !== ADDRESS) throw new Error(own); });
  await step('private key from phrase', () => wallet.generatePrivateKeyFromMnemonic(PHRASE, 0));
  await step('address from phrase', () => wallet.generateAddressFromMnemonic(PHRASE, 0));
  await step('signAndBroadcast', () => wallet.signAndBroadcast({ privateKey: KEY, to: TO, amount: '0.01' }));
  finish();
})();
