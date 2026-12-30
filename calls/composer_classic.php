<?php
// For the packages with the older iexbase interface: fenguoz/tron-api, softinvest/tron-api, alicompu/tron-api, zen-geeks/tron-api.
require __DIR__ . '/lib.php';

$space = getenv('PACKAGE') === 'softinvest/tron-api' ? 'SoftInvest' : 'IEXBase';
$node = fn () => new ("$space\\TronAPI\\Provider\\HttpProvider")(NODE);

$tron = step('new client', fn () => new ("$space\\TronAPI\\Tron")($node(), $node(), $node()));
step('setPrivateKey', fn () => $tron->setPrivateKey(KEY));
step('setAddress', fn () => $tron->setAddress(ADDRESS));
step('generateAddress', fn () => $tron->generateAddress());
$transfer = step('build TRX transfer', fn () => $tron->getTransactionBuilder()->sendTrx(TO, 1, ADDRESS));
$signed = step('signTransaction', fn () => $tron->signTransaction($transfer));
step('sendRawTransaction', fn () => $tron->sendRawTransaction($signed));
step('sendTransaction', fn () => $tron->sendTransaction(TO, 1.0, ADDRESS));
step('token transfer', fn () => $tron->contract(TO)->transfer(TO, '1', ADDRESS));
