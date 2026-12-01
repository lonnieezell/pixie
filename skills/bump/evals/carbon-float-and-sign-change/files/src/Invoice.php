<?php

declare(strict_types=1);

namespace Acme\Billing;

use Carbon\Carbon;
use Carbon\CarbonInterface;

final class Invoice
{
    public function __construct(
        public readonly string $number,
        private Carbon $dueAt,
    ) {
    }

    public function status(CarbonInterface $now): string
    {
        if ($now->lessThanOrEqualTo($this->dueAt)) {
            return 'open';
        }

        $hoursLate = $now->diffInHours($this->dueAt);

        return $hoursLate > 48 ? 'overdue' : 'late';
    }

    public function dueLabel(): string
    {
        return 'Due ' . $this->dueAt->format('M j, Y');
    }
}
