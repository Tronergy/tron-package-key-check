const KEY = process.env.PRACTICE_KEY;
const PHRASE = process.env.PRACTICE_PHRASE;
const ADDRESS = 'TUEZSdKsoDHQMeZwihtdoBiN46zxhGWYdH';
const TO = 'TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t';
const TOKEN = TO;
const NODE = 'http://node.test';

async function step(name, action) {
  let clock;
  try {
    const limit = new Promise((_, reject) => { clock = setTimeout(() => reject(new Error('no answer in 20 s')), 20000); });
    const value = await Promise.race([Promise.resolve().then(action), limit]);
    console.log('CALL ok    ', name);
    return value;
  } catch (error) {
    console.log('CALL failed', name, '-', String(error?.message ?? error).split('\n')[0].slice(0, 200));
  } finally {
    clearTimeout(clock);
  }
}

process.on('unhandledRejection', error => console.log('script note: error outside a call:', String(error?.message ?? error).split('\n')[0].slice(0, 160)));

const finish = () => setTimeout(() => process.exit(0), 1000 * Number(process.env.WAIT_SECONDS ?? 10));

module.exports = { KEY, PHRASE, ADDRESS, TO, TOKEN, NODE, step, finish };
