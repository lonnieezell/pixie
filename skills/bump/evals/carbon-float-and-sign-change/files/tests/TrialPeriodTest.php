<?php

declare(strict_types=1);

namespace Acme\Billing\Tests;

use Acme\Billing\TrialPeriod;
use Carbon\CarbonImmutable;
use PHPUnit\Framework\TestCase;

final class TrialPeriodTest extends TestCase
{
    public function testDaysRemainingPartWayThroughADay(): void
    {
        $trial = TrialPeriod::startingOn('2026-01-01 10:00:00');

        $this->assertSame(11, $trial->daysRemaining(CarbonImmutable::parse('2026-01-04 16:00:00')));
    }

    public function testIsExpiredAfterFourteenDays(): void
    {
        $trial = TrialPeriod::startingOn('2026-01-01 10:00:00');

        $this->assertTrue($trial->isExpired(CarbonImmutable::parse('2026-01-15 10:00:00')));
        $this->assertFalse($trial->isExpired(CarbonImmutable::parse('2026-01-10 10:00:00')));
    }

    public function testEndsOn(): void
    {
        $this->assertSame('2026-01-15', TrialPeriod::startingOn('2026-01-01')->endsOn());
    }
}
