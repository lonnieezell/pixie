use dice::{bucket, coin, replay_hand, roll, shuffle};

#[test]
fn roll_stays_in_range() {
    for _ in 0..1000 {
        let r = roll(6);
        assert!((1..=6).contains(&r));
    }
}

#[test]
fn shuffle_keeps_every_card() {
    let mut deck: Vec<u32> = (1..=52).collect();
    shuffle(&mut deck);
    deck.sort();
    assert_eq!(deck, (1..=52).collect::<Vec<u32>>());
}

#[test]
fn replays_are_repeatable() {
    // Saved replays store only the seed, so this hand must never change.
    assert_eq!(replay_hand(42, 5), vec![28, 29, 46, 34, 52]);
}

#[test]
fn bucket_is_a_percentage() {
    let b = bucket();
    assert!((0.0..100.0).contains(&b));
    let _ = coin();
}
