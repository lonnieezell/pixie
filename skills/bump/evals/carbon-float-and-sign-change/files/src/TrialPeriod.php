<?php

declare(strict_types=1);

namespace Acme\Billing;

use Carbon\CarbonImmutable;
use Carbon\CarbonInterface;

final class TrialPeriod
{
    public const LENGTH_DAYS = 14;

    public function __construct(private CarbonImmutable $startedAt)
    {
    }

    public static function startingOn(string $date): self
    {
        return new self(CarbonImmutable::parse($date));
    }

    public function daysRemaining(CarbonInterface $now): int
    {
        $used = $this->startedAt->diffInDays($now);

        return max(0, self::LENGTH_DAYS - $used);
    }

    public function isExpired(CarbonInterface $now): bool
    {
        return $this->startedAt->diffInDays($now) >= self::LENGTH_DAYS;
    }

    public function endsOn(): string
    {
        return $this->startedAt->addDays(self::LENGTH_DAYS)->format('Y-m-d');
    }
}
