# The cycle table - 60 cycles, index, years, name, element and polarity

The pilot lane could not find this anywhere, so it is written down here. **Nothing in this file is computed by
the app except the index**: the app stores the sixty animal entries and derives the index from the birth year.

## Where the app reads it

| what | where |
| --- | --- |
| the index | `app/index.html:331` - `function cycleIndex(y) { return ((y - 4) % 60 + 60) % 60; }`, called at line 604 (`state.cyc = cycleIndex(y)`) |
| the cycle's text | `app/content/<lang>_animals.json`, **60 entries keyed by the position in the sixty-year cycle** (`app/index.html:513`), read as `C.animals[String(state.cyc)]` (lines 891 and 1920) |
| the register | `app/content/<lang>_m<NN>.json`, built by `pairFile()` at `app/index.html:518` |

So the cycle is not a separate table in the app: index = (year - 4) mod 60, and the name is entry `index` of the
animals file. That is why no `cycles.json` exists.

## Element and polarity

**The app does not carry them.** They are the standard sexagenary reading of the same index and are given here so
the sheet's animal line has something to apply: index 0 is the first year of the cycle, Wood Rat, yang. Element =
(index // 12) mod 5 in the order Wood, Fire, Earth, Metal, Water; polarity = yang when the index is even, yin when
it is odd. If the product ever needs a different convention this line is the only thing to change.

## The table

| index | app name | sign | element | polarity | birth years (1924-2043) | register file |
| --- | --- | --- | --- | --- | --- | --- |
| 00 | The Scout | Rat | Wood | yang | 1924, 1984 | en_m00.json |
| 01 | The Grower | Ox | Wood | yin | 1925, 1985 | en_m01.json |
| 02 | The Headlong | Tiger | Wood | yang | 1926, 1986 | en_m02.json |
| 03 | The Bright Guest | Rabbit | Wood | yin | 1927, 1987 | en_m03.json |
| 04 | The Grand Build | Dragon | Wood | yang | 1928, 1988 | en_m04.json |
| 05 | The Hidden Ledger | Snake | Wood | yin | 1929, 1989 | en_m05.json |
| 06 | The Straight Track | Horse | Wood | yang | 1930, 1990 | en_m06.json |
| 07 | The Fine Line | Goat | Wood | yin | 1931, 1991 | en_m07.json |
| 08 | The Juggler | Monkey | Wood | yang | 1932, 1992 | en_m08.json |
| 09 | The Clear Note | Rooster | Wood | yin | 1933, 1993 | en_m09.json |
| 10 | The Steadfast | Dog | Wood | yang | 1934, 1994 | en_m10.json |
| 11 | The Shared Table | Pig | Wood | yin | 1935, 1995 | en_m11.json |
| 12 | The Bold Trade | Rat | Fire | yang | 1936, 1996 | en_m12.json |
| 13 | The Long Haul | Ox | Fire | yin | 1937, 1997 | en_m13.json |
| 14 | The Territory | Tiger | Fire | yang | 1938, 1998 | en_m14.json |
| 15 | The Careful Host | Rabbit | Fire | yin | 1939, 1999 | en_m15.json |
| 16 | The Crowned Work | Dragon | Fire | yang | 1940, 2000 | en_m16.json |
| 17 | The Precise Point | Snake | Fire | yin | 1941, 2001 | en_m17.json |
| 18 | The Far Current | Horse | Fire | yang | 1942, 2002 | en_m18.json |
| 19 | The Soft Craft | Goat | Fire | yin | 1943, 2003 | en_m19.json |
| 20 | The Inventor | Monkey | Fire | yang | 1944, 2004 | en_m20.json |
| 21 | The Early Riser | Rooster | Fire | yin | 1945, 2005 | en_m21.json |
| 22 | The Fierce Friend | Dog | Fire | yang | 1946, 2006 | en_m22.json |
| 23 | The Open House | Pig | Fire | yin | 1947, 2007 | en_m23.json |
| 24 | The Saver | Rat | Earth | yang | 1948, 2008 | en_m24.json |
| 25 | The Foundation | Ox | Earth | yin | 1949, 2009 | en_m25.json |
| 26 | The Edge Walker | Tiger | Earth | yang | 1950, 2010 | en_m26.json |
| 27 | The Straight Nerve | Rabbit | Earth | yin | 1951, 2011 | en_m27.json |
| 28 | The Wide Welcome | Dragon | Earth | yang | 1952, 2012 | en_m28.json |
| 29 | The Still Pool | Snake | Earth | yin | 1953, 2013 | en_m29.json |
| 30 | The Free Stride | Horse | Earth | yang | 1954, 2014 | en_m30.json |
| 31 | The Maker's Eye | Goat | Earth | yin | 1955, 2015 | en_m31.json |
| 32 | The Quick Trick | Monkey | Earth | yang | 1956, 2016 | en_m32.json |
| 33 | The First Word | Rooster | Earth | yin | 1957, 2017 | en_m33.json |
| 34 | The Watch | Dog | Earth | yang | 1958, 2018 | en_m34.json |
| 35 | The Full Cellar | Pig | Earth | yin | 1959, 2019 | en_m35.json |
| 36 | The Sharp Account | Rat | Metal | yang | 1960, 2020 | en_m36.json |
| 37 | The Anvil | Ox | Metal | yin | 1961, 2021 | en_m37.json |
| 38 | The Night Line | Tiger | Metal | yang | 1962, 2022 | en_m38.json |
| 39 | The Grace Note | Rabbit | Metal | yin | 1963, 2023 | en_m39.json |
| 40 | The Rising Name | Dragon | Metal | yang | 1964, 2024 | en_m40.json |
| 41 | The Quiet Plan | Snake | Metal | yin | 1965, 2025 | en_m41.json |
| 42 | The Fast Lane | Horse | Metal | yang | 1966, 2026 | en_m42.json |
| 43 | The Warm Studio | Goat | Metal | yin | 1967, 2027 | en_m43.json |
| 44 | The Fixer | Monkey | Metal | yang | 1968, 2028 | en_m44.json |
| 45 | The Timekeeper | Rooster | Metal | yin | 1969, 2029 | en_m45.json |
| 46 | The Fair Deal | Dog | Metal | yang | 1970, 2030 | en_m46.json |
| 47 | The Honest Coin | Pig | Metal | yin | 1971, 2031 | en_m47.json |
| 48 | The Quiet Broker | Rat | Water | yang | 1972, 2032 | en_m48.json |
| 49 | The Deep Well | Ox | Water | yin | 1973, 2033 | en_m49.json |
| 50 | The Trailblazer | Tiger | Water | yang | 1974, 2034 | en_m50.json |
| 51 | The Soft Step | Rabbit | Water | yin | 1975, 2035 | en_m51.json |
| 52 | The Magnet | Dragon | Water | yang | 1976, 2036 | en_m52.json |
| 53 | The Close Reader | Snake | Water | yin | 1977, 2037 | en_m53.json |
| 54 | The Sure Foot | Horse | Water | yang | 1978, 2038 | en_m54.json |
| 55 | The Steady Hand | Goat | Water | yin | 1979, 2039 | en_m55.json |
| 56 | The Mechanic | Monkey | Water | yang | 1980, 2040 | en_m56.json |
| 57 | The Exact Measure | Rooster | Water | yin | 1981, 2041 | en_m57.json |
| 58 | The Night Vigil | Dog | Water | yang | 1982, 2042 | en_m58.json |
| 59 | The Warm Feast | Pig | Water | yin | 1983, 2043 | en_m59.json |

Checks against tonight's work: index 49 = 1973 and 2033; 51 = 1975 and 2035 (the Soft Step); 53 = 1977 and 2037.
Those are the years the m49, m51 and m53 registers stand for, and the ones the rebuild order is set against.
