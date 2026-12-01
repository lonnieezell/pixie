use rand::rngs::StdRng;
use rand::seq::SliceRandom;
use rand::{thread_rng, Rng, SeedableRng};

/// Roll one die with the given number of sides.
pub fn roll(sides: u32) -> u32 {
    thread_rng().gen_range(1..=sides)
}

/// Flip a fair coin.
pub fn coin() -> bool {
    rand::random()
}

/// Shuffle a deck in place.
pub fn shuffle(deck: &mut [u32]) {
    deck.shuffle(&mut thread_rng());
}

/// Deal a repeatable hand for replays: the same seed must always give the same hand.
pub fn replay_hand(seed: u64, size: usize) -> Vec<u32> {
    let mut rng = StdRng::seed_from_u64(seed);
    (0..size).map(|_| rng.gen_range(1..=52)).collect()
}

/// A random percentage, used for A/B bucketing.
pub fn bucket() -> f64 {
    let mut rng = thread_rng();
    rng.gen::<f64>() * 100.0
}
