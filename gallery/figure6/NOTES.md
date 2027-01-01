# Pilot trading, forecast and fee scenarios

## What the public records support

The 210 trajectories in `products/token_age.csv` give ten launches per platform and UTC date for 8–14 October 2026. Their grouped series identifiers omit the launch chronology. They support counts of tokens with trades, including trades in another transaction. They cannot reconstruct the train/test split, count individual trades or recover order sizes.

The first 72 hours cover the original venues and three verified successor pools. A verified exchange has positive absolute token and quote amounts. All 630 token-day indicators resolve. In 60 Solana token-days a positive witness suffices to establish activity but additional events may be missing. The other 570 token-days have complete event counts in the tracked venues. A transaction may contain multiple buys or sells. This pilot establishes trading activity, without testing whether a trade could have executed for an arbitrary token, order size or wallet.

The complete platform-level counts and lower bounds are in `trade_counts.json`. The 939 witnessed events in 678 transactions include 518 buys and 421 sells. Sales were witnessed on at least 45 tokens. Those observations cannot identify independent buyers, all venues or USD returns.

## Predict trading in the next 24 hours

At token age 24 h, classify each token by whether a trade occurred outside its creation transaction during the first day. Predict whether any verified exchange occurs in the following 24 hours. Fit each probability as the empirical proportion in its training group, without smoothing. Pool tokens with equal platform sampling. This is an exploratory forecast for the pilot and its particular calendar week.

The target matures at age 48 h. Use 90 launches on 8–10 October for training, omit the 30 launches on 11 October, then test on 90 launches on 12–14 October. Holding out 11 October ensures every training outcome has matured before the earliest test forecast. Data available only after the forecast time are excluded from the predictor. All dates are UTC.

| First-day trade outside creation | Training day-two active | Test day-two active |
|---|---:|---:|
| Yes | 6 / 34 | 7 / 38 |
| No | 0 / 56 | 0 / 52 |

The test Brier score, the mean squared error of predicted probabilities, is 0.063476 for this split, 0.070370 for separate platform means and 0.071852 for the pooled mean of 6/90. Lower is better. With seven positive test outcomes and an unsmoothed zero forecast for one group, these differences require evaluation in later cohorts. The zero counts do not imply zero underlying probability.

Run `python3 check_scores.py` in the directory containing `trade_forecast.json`. This requires only Python and the aggregate file. The checker recomputes all three scores from the group counts.

## Four.meme amounts

A separate stress test in `fee_basket.json` applies the documented F05 minimum and a hypothetical lower one to fixed positive quote amounts. The Four.meme V2 sample contains 71 exchanges at launch venues. Three use another quote asset. The remaining 68 use the native-asset convention of a zero quote address and 18 BNB decimal places. Their signed quote amounts reconcile to manager funds at the ends of the creation block and the three daily checkpoints for 51 tokens. Use the unsigned quote leg as the fee basis. A quote amount differs from wallet cost or net sale receipts.

Every native event's recorded base-fee field matches one percent of its raw quote, truncated to integer units. F22 distinguishes this field from taxes and other charges. The guide minimum cannot be assumed to have applied. Of 68 native events, 55 fall below 0.01 BNB, three are at least 0.01 but below 0.05 and ten are at least 0.05. Only 13 events on two tokens enter the protected basket. With a 1% rate and the guide minimum of 0.001 BNB, ten of those 13 have fees within 2%. With the scenario minimum of 0.0002 BNB, all 13 do. Repriced basket fees fall from 0.02035 to 0.01804 BNB, an 11.36% decrease calculated before rounding. This arithmetic holds events fixed. It does not estimate observed fee savings or behaviour.

## Private reconstruction

The following commands require authorised private evidence from the original pilot. Keep that evidence local. The programs emit coarse aggregates only, with no trade identifiers, token-level dates or payment histories. Supply the replication dataset path for the fee-rule and rights checks.

```sh
python3 trade_counts.py /private/pilot/outputs
python3 trade_forecast.py /private/pilot/outputs/token_age_trade.csv
python3 fee_basket.py --evidence /private/pilot/outputs --dataset /path/to/hub/dataset
```
