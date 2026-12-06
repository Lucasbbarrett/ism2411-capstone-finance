# Finance Capstone Video Script

Lucas Barrett | ISM2411

Keep your face and screen visible. Open the charts in advance. The directions in italics are for you. Rehearse once with a timer and keep the recording under five minutes.

## Start with the project

*Show the report title or GitHub README.*

Hi, I’m Lucas Barrett. For my capstone, I looked at a small-business loan portfolio from a fictional community bank in Florida. The file started with 5,000 records. I removed 40 duplicates, leaving 4,960 loans. I fixed industry names and converted the dollar amounts so that the default losses would still count as negative numbers.

## Walk through the main result

*Open Chart 3, `03_rates_and_losses.png`. Point to the under-650 band and then the 750-and-up band.*

The main question I wanted to answer was whether higher interest rates on riskier loans cover the losses when borrowers default.

The chart groups loans by the borrower’s credit score. Under each group, you can see its average annual interest rate. The green bars show what the bank earned on paid-off loans. The red bars show the losses from loans that defaulted. The diamond is what’s left after combining those gains and losses. Each amount is shown per 100 dollars originally lent, so I can compare groups even when they had different amounts of money on the line.

For borrowers with scores under 650, the average annual interest rate was 13.11 percent. For every 100 dollars originally lent in that group, the bank earned about 2 dollars and 66 cents from paid-off loans and lost about 33 dollars and 76 cents from defaults. That left a net loss of 31 dollars and 9 cents per 100 dollars lent. The values are rounded separately.

For borrowers with scores of 750 or higher, the average rate was about 7.24 percent, and the bank lost 9 dollars and 12 cents per 100 dollars lent. So the lower-score group had a higher stated rate and still lost more than three times as much per dollar lent.

I used only loans that had already been paid off or had defaulted. Current and late loans could still go either way, so I compared only loans where the final outcome was known. In that same group of resolved loans, 60.8 percent of the under-650 loans defaulted, compared with 16.4 percent in the 750-and-up band. That helps explain why losses were so much larger in the lowest score group.

## Mention one other finding

*Show Chart 2, `02_profit_by_industry.png`, and point to Restaurants and Technology.*

I also compared profit across industries using all 4,960 loans. Restaurants showed the biggest loss, at about 4.61 million dollars across 688 loans. Technology was the most profitable in the snapshot, at about 1.97 million dollars across 609 loans. That tells me where I’d begin looking more closely.

## End with the recommendation

If I had more time, I’d follow currently active loans until they reached a final outcome. I’d also compare loans of a similar age, size, and length to see whether the pattern holds up.

My recommendation is for the bank to start by reviewing its restaurant loans and checking how it assesses repayment ability and sets rates on similar applications. Restaurants were the biggest source of losses in this data, and charging a higher rate didn’t cover observed losses in the lowest score group. A closer review would give the bank a better reason for changing its lending process. Thanks for watching.

---

Before recording, do a quick audio and screen test. When the video is ready, upload it to YouTube as **Public**, confirm it plays in a private window, and add the link near the top of the README.
