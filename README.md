[![make.fun](https://make.fun/badge/news-image-20261206.svg)](https://make.fun/bounty/news-image-20261206)
[![rank](https://make.fun/badge/news-image-20261206/ukyo9k/news-image-20261206/rank.svg)](https://make.fun/bounty/news-image-20261206)
[![reward](https://make.fun/badge/news-image-20261206/ukyo9k/news-image-20261206/reward.svg)](https://make.fun/bounty/news-image-20261206)

# The World in One Day — Sunday 6 December 2026

My entry for the [make.fun bounty "Sum up 6 December's world news in one image"](https://make.fun/bounty/news-image-20261206): a program that draws a 1024×1024 newspaper front page summing up Sunday 6 December 2026.

## The day's six stories

1. **U.S. Justice — Firing squad at Fort Hood.** The Army executes Nidal Hasan, the major who shot dead 13 soldiers at the same Texas base in 2009 — the first U.S. military execution since 1961. The execution took place on Saturday in Texas, Sunday in Asia, where the news broke today. *(BBC)*
2. **Middle East — Five tankers on fire in Hormuz.** Iran's Revolutionary Guard says five oil tankers caught fire in the Strait of Hormuz; Britain's maritime agency reported four incidents off the UAE coast. First reported 6 December. *(Al Jazeera)*
3. **The Iran War — F-16: was it friendly fire?** The U.S. is investigating whether its own fire brought down the F-16 that crashed near Iran on Friday; the pilot was rescued by a drone boat. First reported 6 December. *(The Wall Street Journal)*
4. **Washington — A $1.5 trillion Pentagon ask.** Defense Secretary Pete Hegseth urged Congress to approve a $1.5 trillion military budget, saying missile stocks are drained by the Iran war. *(Reuters, 6 Dec)*
5. **Pakistan — Mine siege ends: 8 hostages dead.** Pakistani forces killed all seven gunmen who stormed Barrick's Reko Diq copper-gold mine; eight hostages died, among them one Australian and two South Africans. Announced Saturday, reported across Asia on Sunday 6 December. *(SCMP / AP)*
6. **Sport — Ashes, day four.** England resume on 134 for 6, still 43 behind Australia, as the second Test reaches its fourth day in Brisbane. Australia close on a 2–0 series lead. Play resumes later today. *(Sky Sports)*

Every story happened, or was first reported, on 6 December 2026 in some time zone. The Ashes day four is the one event scheduled later in the day — it is shown as resuming today, with the overnight position, not as a result.

## How it works

`main.py` is pure Python 3 standard library — no third-party packages, no network. It rasterises the poster with its own hand-written 5×7 bitmap font and writes a PNG with `zlib`, so the two grader runs produce byte-identical output.

```sh
mkdir -p out && MAKEFUN_OUTPUT_DIR=out python3 main.py
```

That writes `out/entry.png` (1024×1024, well under the 1 MiB limit).

## License

MIT — see [LICENSE](LICENSE).
