import lib from './lib.cjs';
const { KEY, ADDRESS, NODE, step, finish } = lib;

const library = await step('load', () => import(process.env.PACKAGE));
const runtime = await step('load runtime', () => import(`${process.env.PACKAGE}/runtime`));
const TronWallet = library?.TronWallet ?? runtime?.TronWallet;
const TronSigner = library?.TronSigner ?? runtime?.TronSigner;
const wallet = await step('new TronWallet', () => new TronWallet(KEY, NODE));
await step('sign message', () => wallet.signMessage('test'));
await step('send', () => wallet.sendTransaction({ to: '0xa614f803b6fd780986a42c78ec9c7f77e6ded13c', value: 1000, gasLimit: 100000, gasPrice: 100 }));
await step('signer address is right', async () => {
  const signer = await TronSigner.connectWithSigner({ name: 'tron', chainId: 728126428, domainId: 728126428, protocol: 'tron', rpcUrls: [{ http: NODE }] }, KEY);
  if (signer.getSignerAddress() !== ADDRESS) throw new Error(signer.getSignerAddress());
});
finish();
