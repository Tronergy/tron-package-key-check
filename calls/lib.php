<?php
error_reporting(E_ALL & ~E_DEPRECATED & ~E_WARNING);
require '/pkg/vendor/autoload.php';

const ADDRESS = 'TUEZSdKsoDHQMeZwihtdoBiN46zxhGWYdH';
const TO = 'TR7NHqjeKQxGTCi8q8ZY4pL8otSzgjLj6t';
const NODE = 'http://node.test';
define('KEY', getenv('PRACTICE_KEY'));
define('PHRASE', getenv('PRACTICE_PHRASE'));

function step(string $name, callable $action): mixed
{
    try {
        $value = $action();
        echo "CALL ok     $name\n";
        return $value;
    } catch (Throwable $error) {
        echo "CALL failed $name - ", substr(strtok(get_class($error) . ' ' . $error->getMessage(), "\n"), 0, 200), "\n";
        return null;
    }
}

function same(string $actual): void
{
    if ($actual !== ADDRESS) {
        throw new Exception($actual);
    }
}

register_shutdown_function(fn () => sleep((int) (getenv('WAIT_SECONDS') ?: 10)));
