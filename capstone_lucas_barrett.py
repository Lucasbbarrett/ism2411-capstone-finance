"""
ISM2411 Capstone — Small-Business Loan Portfolio
Author: Lucas Barrett
Date: December 6, 2026

Business questions
1. Do borrowers with lower credit scores default more often?
2. Which industries earn the bank money, and which lose money?
3. Do higher rates on riskier loans cover default losses?

AI disclosure: ChatGPT drafted the Python code, checked the calculations,
and drafted the report and video notes.
"""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.ticker import FuncFormatter, PercentFormatter
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.platypus import Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer


# 1. LOAD
root = Path(__file__).resolve().parent
data_folder = root / "data"
chart_folder = root / "charts"
chart_folder.mkdir(exist_ok=True)

loans = pd.read_csv(data_folder / "capstone_finance.csv")
print("Raw shape:", loans.shape)
print(loans.head().to_string(index=False))
loans.info()
print("\nRaw missing values:\n", loans.isna().sum().to_string())
print("\nRaw summary:\n", loans.describe(include="all").to_string())
print("\nRaw industry spellings:\n", loans["Industry"].value_counts().to_string())
print("Exact duplicate rows:", loans.duplicated().sum())

# Raw inspection: headers use spaces and capitals. Dates mix formats and junk.
# Loan amount and profit contain currency symbols. Industries have inconsistent
# spelling and spacing. Some dates, regions and scores are blank. The employee
# count includes a 9,999 placeholder. Duplicate rows repeat existing loan IDs.


# 2. CLEAN
# Remove identical records before conversions so each loan is counted once.
loans = loans.drop_duplicates().copy()

# Standardize column names so every downstream reference uses the same format.
loans.columns = loans.columns.str.strip().str.lower().str.replace(" ", "_")

# Parse real dates in mixed formats. Keep undated loans because none of the
# questions groups by date, and losing those rows would change the totals.
loans["application_date"] = pd.to_datetime(
    loans["application_date"].str.strip(), format="mixed", errors="coerce"
)

# Convert currency text to numbers. Keep the minus sign so defaults count as losses.
for column in ["loan_amount", "profit"]:
    amount = loans[column].str.replace("$", "", regex=False).str.replace(",", "", regex=False)
    loans[column] = pd.to_numeric(amount, errors="coerce")

# Apply consistent category spelling so the same industry is counted together.
loans["industry"] = loans["industry"].str.strip().str.title().replace(
    {"Resturants": "Restaurants", "Constrction": "Construction"}
)

# Label missing regions without guessing a location for the loan.
loans["region"] = loans["region"].str.strip().replace("", pd.NA).fillna("Unknown")

# Keep missing scores unknown rather than putting those loans in a guessed band.
loans["credit_score"] = loans["credit_score"].where(loans["credit_score"].between(300, 850))

# Blank the employee placeholder without discarding the loan's usable fields.
loans["employees"] = loans["employees"].mask(loans["employees"].eq(9999)).astype("Int64")

print("Clean shape:", loans.shape)
print("Unique loan IDs:", loans["loan_id"].nunique())


# 3. DERIVED COLUMNS
score_labels = ["Under 650", "650-699", "700-749", "750+"]
loans["score_band"] = pd.cut(
    loans["credit_score"], bins=[0, 650, 700, 750, 851], labels=score_labels, right=False
)
loans["defaulted"] = loans["loan_status"].eq("Default")

# Use final outcomes for score comparisons so active and late loans are not
# counted as successful repayments while their outcome is still unknown.
resolved_status = loans["loan_status"].isin(["Paid Off", "Default"])
resolved = loans.loc[resolved_status & loans["score_band"].notna()].copy()


# 4. DESCRIPTIVE SUMMARY
print("\nClean summary:\n", loans.describe().to_string())
print("\nLoan status counts:\n", loans["loan_status"].value_counts().to_string())
print("\nUnusable dates:", loans["application_date"].isna().sum())
print("Unknown regions:", loans["region"].eq("Unknown").sum())
print("Missing credit scores:", loans["credit_score"].isna().sum())
print("Resolved loans with scores:", len(resolved))

plt.rcParams.update({
    "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
    "axes.titleweight": "bold", "axes.axisbelow": True,
})
blue = "#226987"
green = "#247467"
red = "#A54437"
gray = "#DFE6EB"


# 5. BUSINESS QUESTION 1
# Do borrowers with lower credit scores default more often?
default_summary = resolved.groupby("score_band", observed=True).agg(
    loans=("loan_id", "size"), defaults=("defaulted", "sum")
).reindex(score_labels)
default_summary["default_rate"] = default_summary["defaults"] / default_summary["loans"]
print("\nDefaults by credit score band:\n", default_summary.round(4).to_string())

fig, ax = plt.subplots(figsize=(7.3, 2.65))
positions = range(len(score_labels))
bars = ax.bar(positions, default_summary["default_rate"], color=[red, blue, blue, blue], width=0.63)
ax.bar_label(bars, labels=[f"{rate:.1%}" for rate in default_summary["default_rate"]], padding=3)
ax.set_xticks(list(positions), [
    f"{band}\n(n={int(count)})" for band, count in zip(score_labels, default_summary["loans"])
])
ax.set(title="Defaults were more common at lower credit scores", xlabel="Borrower credit score",
       ylabel="Default rate among resolved loans", ylim=(0, 0.75))
ax.yaxis.set_major_formatter(PercentFormatter(1.0))
ax.grid(axis="y", color=gray)
fig.tight_layout()
chart_1 = chart_folder / "01_default_rate.png"
fig.savefig(chart_1, dpi=160, bbox_inches="tight")
plt.close(fig)

# 223 of 367 loans under 650 defaulted (60.8%), versus 22 of 134 at 750+
# (16.4%). That is a 44.3 percentage-point gap before rounding the two rates.


# 6. BUSINESS QUESTION 2
# Which industries earn the bank money, and which lose money?
industry_summary = loans.groupby("industry").agg(
    net_profit=("profit", "sum"), loan_count=("loan_id", "size")
).sort_values("net_profit")
print("\nProfit by industry:\n", industry_summary.round(2).to_string())
print(f"Net recorded portfolio profit: ${loans['profit'].sum():,.2f}")

fig, ax = plt.subplots(figsize=(7.3, 2.85))
profits_millions = industry_summary["net_profit"] / 1_000_000
bars = ax.barh(industry_summary.index, profits_millions,
               color=[green if profit >= 0 else red for profit in profits_millions])
ax.bar_label(bars, labels=[f"{value:+.2f}" for value in profits_millions], padding=4, fontsize=9)
ax.axvline(0, color="#485763", linewidth=0.9)
ax.set(title="Restaurant losses outweighed any one industry's gains",
       xlabel="Net recorded profit (USD millions)", ylabel="Industry", xlim=(-5.6, 3.0))
ax.grid(axis="x", color=gray)
fig.tight_layout()
chart_2 = chart_folder / "02_profit_by_industry.png"
fig.savefig(chart_2, dpi=160, bbox_inches="tight")
plt.close(fig)

# Restaurants lost $4.61 million across 688 loans. Technology led with
# $1.97 million in net recorded profit across 609 loans.


# 7. BUSINESS QUESTION 3
# Do higher rates on riskier loans cover default losses?
# Compare recorded gains and losses per $100 lent within each resolved group.
# This accounts for different group sizes and original principal amounts.
resolved["paid_off_profit"] = resolved["profit"].where(resolved["loan_status"].eq("Paid Off"), 0)
resolved["default_profit"] = resolved["profit"].where(resolved["defaulted"], 0)

pricing = resolved.groupby("score_band", observed=True).agg(
    mean_rate=("interest_rate", "mean"),
    principal=("loan_amount", "sum"),
    paid_off_profit=("paid_off_profit", "sum"),
    default_profit=("default_profit", "sum"),
).reindex(score_labels)
pricing["gain_per_100"] = 100 * pricing["paid_off_profit"] / pricing["principal"]
pricing["loss_per_100"] = 100 * pricing["default_profit"] / pricing["principal"]
pricing["net_per_100"] = pricing["gain_per_100"] + pricing["loss_per_100"]
print("\nInterest rates and realized results:\n", pricing.round(2).to_string())

fig, ax = plt.subplots(figsize=(7.3, 3.0))
ax.bar(positions, pricing["gain_per_100"], color=green, width=0.55, label="Paid-off gains")
ax.bar(positions, pricing["loss_per_100"], color=red, width=0.55, label="Default losses")
ax.scatter(positions, pricing["net_per_100"], marker="D", color="#152C42", s=25, zorder=3,
           label="Net")
for x, value in enumerate(pricing["net_per_100"]):
    ax.annotate(f"-${abs(value):.2f}", (x, value), xytext=(0, 8), textcoords="offset points",
                ha="center", color="#152C42", fontsize=8.5, fontweight="bold",
                bbox={"facecolor": "white", "edgecolor": "none", "pad": 1.5})
ax.set_xticks(list(positions), [
    f"{band}\n{rate:.2f}% avg. rate" for band, rate in zip(score_labels, pricing["mean_rate"])
])
ax.set(title="Higher rates did not offset losses in the resolved loans",
       xlabel="Credit score band and mean stated annual rate",
       ylabel="USD per $100 originally lent", ylim=(-38, 8))
ax.yaxis.set_major_formatter(FuncFormatter(lambda value, _: f"${value:,.0f}" if value >= 0 else f"-${abs(value):,.0f}"))
ax.axhline(0, color="#485763", linewidth=0.9)
ax.grid(axis="y", color=gray)
ax.legend(loc="upper center", ncols=3, frameon=False, fontsize=8)
fig.tight_layout()
chart_3 = chart_folder / "03_rates_and_losses.png"
fig.savefig(chart_3, dpi=160, bbox_inches="tight")
plt.close(fig)

# Under 650 averaged 13.11% annual interest and lost $31.09 per $100 lent. The 750+
# group averaged 7.24% annual interest and lost $9.12. This is a resolved-loan snapshot.


# 8. SAVE CLEAN DATA
loans.to_csv(data_folder / "clean_data.csv", index=False)

# Build the two-page report using the same tables and chart files the script made.
styles = getSampleStyleSheet()
styles.add(ParagraphStyle("ReportTitle", fontName="Helvetica-Bold", fontSize=24,
                           leading=27, textColor=HexColor("#182D40"), spaceAfter=7))
styles.add(ParagraphStyle("ReportMeta", fontName="Helvetica", fontSize=10, leading=13,
                           textColor=HexColor("#43596B"), spaceAfter=12))
styles.add(ParagraphStyle("Finding", fontName="Helvetica-Bold", fontSize=14,
                           leading=17, textColor=HexColor("#182D40"), spaceBefore=8, spaceAfter=5))
styles.add(ParagraphStyle("ReportBody", fontName="Helvetica", fontSize=10.5,
                           leading=14, textColor=HexColor("#182D40"), spaceAfter=7))
styles.add(ParagraphStyle("ReportFooter", fontName="Helvetica", fontSize=9,
                           leading=12, alignment=TA_CENTER, textColor=HexColor("#43596B")))

low = default_summary.iloc[0]
high = default_summary.iloc[-1]
net = loans["profit"].sum()
restaurants = industry_summary.loc["Restaurants"]
technology = industry_summary.loc["Technology"]
low_price = pricing.iloc[0]
high_price = pricing.iloc[-1]

def report_chart(path, width=500):
    chart = Image(str(path))
    chart.drawHeight = chart.imageHeight * width / chart.imageWidth
    chart.drawWidth = width
    return chart


report = SimpleDocTemplate(str(root / "finance_capstone_report.pdf"), pagesize=letter,
                           leftMargin=48, rightMargin=48, topMargin=35, bottomMargin=34,
                           title="Small-Business Loan Portfolio", author="Lucas Barrett")
story = [
    Paragraph("Small-Business Loan Portfolio", styles["ReportTitle"]),
    Paragraph("Lucas Barrett | ISM2411 Capstone | December 2026", styles["ReportMeta"]),
    Paragraph(f"I analyzed {len(loans):,} unique loans from a fictional Florida community bank. "
              f"The portfolio recorded a net loss of ${abs(net) / 1_000_000:.2f} million at the time of the snapshot.",
              styles["ReportBody"]),
    Paragraph("1. Do borrowers with lower credit scores default more often?", styles["Finding"]),
    Paragraph(f"<b>Yes, among loans with a final outcome.</b> The under-650 group had "
              f"{int(low['defaults'])} defaults in {int(low['loans'])} loans ({low['default_rate']:.1%}). "
              f"In the 750+ group, {int(high['defaults'])} of {int(high['loans'])} defaulted "
              f"({high['default_rate']:.1%}). The gap was "
              f"{100 * (low['default_rate'] - high['default_rate']):.1f} percentage points.",
              styles["ReportBody"]),
    report_chart(chart_1),
    Paragraph("2. Which industries earn the bank money, and which lose money?", styles["Finding"]),
    Paragraph(f"<b>Technology led. Restaurants lost the most.</b> Technology recorded "
              f"${technology['net_profit'] / 1_000_000:.2f} million across {int(technology['loan_count'])} loans. "
              f"Restaurants lost ${abs(restaurants['net_profit']) / 1_000_000:.2f} million across "
              f"{int(restaurants['loan_count'])} loans. Four of eight industries recorded a loss.",
              styles["ReportBody"]),
    report_chart(chart_2),
    PageBreak(),
    Paragraph("Pricing and default losses", styles["ReportTitle"]),
    Paragraph("Small-Business Loan Portfolio | Findings and recommendation", styles["ReportMeta"]),
    Paragraph("3. Do higher rates on riskier loans cover default losses?", styles["Finding"]),
    Paragraph(f"<b>No, in the observed resolved loans.</b> The under-650 band averaged "
              f"{low_price['mean_rate']:.2f}% stated annual rate and lost ${abs(low_price['net_per_100']):.2f} per "
              f"$100 originally lent. The 750+ band averaged {high_price['mean_rate']:.2f}% and lost "
              f"${abs(high_price['net_per_100']):.2f} per $100. In the under-650 band, gains of "
              f"${low_price['gain_per_100']:.2f} per $100 covered only a small part of "
              f"${abs(low_price['loss_per_100']):.2f} in default losses.", styles["ReportBody"]),
    report_chart(chart_3),
    Paragraph("Recommendation", styles["Finding"]),
    Paragraph("Start by reviewing restaurant loans and how pricing and repayment checks are set on "
              "similar applications. Restaurants had the largest recorded loss, and the higher stated "
              "rates in the lowest score band did not cover its observed default losses. Before changing "
              "lending policy, compare loans of similar age, size and term, and track the performance of "
              "current loans as they reach a final outcome.", styles["ReportBody"]),
    Paragraph("How to read the numbers", styles["Finding"]),
    Paragraph(f"Industry totals include every unique loan and use recorded profit to date. The two "
              f"credit-score comparisons use {len(resolved):,} paid-off or defaulted loans with a recorded "
              "score. Active and late loans are still unresolved, so these comparisons do not estimate "
              "lifetime default rates or the effect of setting a higher interest rate. Net per $100 uses "
              "recorded profit divided by original principal, so it is not an annual return.",
              styles["ReportBody"]),
    Spacer(1, 11),
    Paragraph("Source: Course-supplied Small-Business Loan Portfolio CSV.", styles["ReportFooter"]),
]
report.build(story)
print("\nSaved cleaned data, three chart PNGs, and the PDF report.")
