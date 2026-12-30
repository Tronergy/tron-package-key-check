// The package leaves out ".js" and "/index.js" in its own imports, so Node.js needs help to load it.
import { registerHooks } from 'node:module';
registerHooks({ resolve(name, context, next) {
  const endings = name.startsWith('.') ? ['', '.js', '/index.js'] : ['', '.js'];
  for (const ending of endings) { try { return next(name + ending, context); } catch (error) { if (ending === endings.at(-1)) throw error; } }
} });

const { default: lib } = await import('./lib.cjs');
const { KEY, ADDRESS, TO, NODE, step, finish } = lib;

const library = await step('load', () => import(process.env.PACKAGE));
const client = await step('createTronWeb', () => library.createTronWeb({ rpcUrl: NODE, networkKey: 'tron', privateKey: KEY }));
await step('own address is right', () => { if (client.defaultAddress.base58 !== ADDRESS) throw new Error(client.defaultAddress.base58); });
await step('sign and send TRX', () => client.trx.sendTransaction(TO, 1000));
await step('TronWalletClient', () => new library.TronWalletClient(KEY));
finish();
