<?php
require __DIR__ . '/lib.php';
use IEXBase\TronAPI\Configuration\NodeConfiguration;
use IEXBase\TronAPI\Crypto\LocalPrivateKeySigner;
use IEXBase\TronAPI\Tron;
use IEXBase\TronAPI\Value\Address;
use IEXBase\TronAPI\Value\Amount;

$signer = step('new LocalPrivateKeySigner', fn () => new LocalPrivateKeySigner(KEY));
step('own address is right', fn () => same($signer->address()->toBase58()));
step('signDigest', fn () => $signer->signDigest(str_repeat('11', 32)));
$tron = step('new client', fn () => Tron::create(NodeConfiguration::custom(fullNodeUri: NODE, solidityNodeUri: NODE, indexerUri: NODE, jsonRpcUri: NODE . '/jsonrpc')));
$transfer = step('build TRX transfer', fn () => $tron->transfers()->createTrxTransfer($signer->address(), Address::fromBase58(TO), Amount::fromDecimal('1')));
$signed = step('sign TRX transfer', fn () => $tron->transactions()->appendSignature($transfer, $signer));
step('broadcast', fn () => $tron->transactions()->broadcast($signed));
