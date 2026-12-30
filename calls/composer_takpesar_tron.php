<?php
require __DIR__ . '/lib.php';

$tron = step('new client with key', fn () => new Tak\Tron\API(apiurl: NODE, privatekey: KEY, wallet: ADDRESS));
step('setPrivateKey', fn () => $tron->setPrivateKey(KEY));
step('generateAddress', fn () => $tron->generateAddress());
step('create, sign and send TRX transfer', fn () => $tron->createTransaction(TO, 1));
