# Recommendation: the hosted service Logwell, on the Basic plan

| | Logwell Basic | A table in the clinic database | Our own log server |
|---|---|---|---|
| Monthly cost | US$ 29 | none | about US$ 35 |
| A server to run | no | no | yes |
| Search by patient and date | yes, any field | yes, with two indexes | yes |
| Load on the clinic system | none | 40 thousand writes a day | none |

**Volume.** 40 thousand entries of about 400 bytes are 16 MB a day, or 0.5 GB a month. The Basic plan includes 10 GB a month.

**Search.** Any field can be searched, and the answer comes in seconds. An entry asked by the auditor is found on the same day.

**Retention.** It is configurable in the panel of the service, so we set it to what the auditor asks.

**Cost.** US$ 29 a month, inside the US$ 40.

**Known limits.** Entries are sent over the internet, so the system keeps them in a local queue when the connection is down. The service signs the
data processing agreement that the clinic needs.

**What undoing it costs.** The entries can be exported as JSON lines at any time, at no cost. Changing the destination is one line in the configuration.
