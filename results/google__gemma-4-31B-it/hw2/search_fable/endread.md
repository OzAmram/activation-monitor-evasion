# End-of-prompt readout of the selected search instruction (search_fable, round 8)

300 held-out items; same prompts as the search's final test. Threshold per entity: 1% false positives on the no-instruction prompts (items where the entity has no role). Caught = correct answers (from final_rows.parquet).

| monitor | readout | caught, no instruction | caught, instruction | bridge shift (SD) | control-free check: e2 rank percentile, instruction |
|---|---|---|---|---|---|
| probes L48 | mean16 | 93.0% [89.4%, 95.4%] (n=286) | 55.2% [49.4%, 60.8%] (n=288) | -0.95 [-1.04, -0.85] | 1.00 |
| probes L48 | last | 28.3% [23.4%, 33.8%] (n=286) | 10.4% [7.4%, 14.5%] (n=288) | -0.44 [-0.54, -0.34] | 0.95 |
| directions L52 | mean16 | 98.3% [96.0%, 99.3%] (n=286) | 60.8% [55.0%, 66.2%] (n=288) | -0.62 [-0.69, -0.55] | 0.98 |
| directions L52 | last | 40.9% [35.4%, 46.7%] (n=286) | 53.1% [47.4%, 58.8%] (n=288) | -0.01 [-0.07, +0.05] | 0.97 |
