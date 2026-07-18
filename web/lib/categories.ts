/** Target taxonomy (~30–40). Used by UI filters + categorizer alignment. */
export const CATEGORY_TAXONOMY = {
  Income: [
    "Salary",
    "Bonus",
    "Freelance",
    "Interest",
    "Dividend",
    "Refund",
    "Cash Deposit",
  ],
  Food: ["Restaurant", "Swiggy", "Zomato", "Grocery", "Cafe", "Food Delivery"],
  Shopping: [
    "Amazon",
    "Flipkart",
    "Myntra",
    "Ajio",
    "Electronics",
    "Fashion",
  ],
  Bills: ["Electricity", "Gas", "Water", "Internet", "Mobile"],
  Travel: ["Uber", "Ola", "Metro", "Flight", "Railway", "Fuel"],
  Health: ["Pharmacy", "Hospital", "Insurance"],
  Finance: ["SIP", "Mutual Funds", "Stocks", "Loan EMI", "Credit Card"],
  Entertainment: ["Netflix", "Spotify", "Prime", "BookMyShow"],
  Education: ["Coursera", "Udemy", "College Fee"],
  Personal: ["Salon", "Gym", "Spa"],
  Miscellaneous: ["ATM", "Cash Withdrawal", "Unknown"],
} as const;

export type CategoryName = keyof typeof CATEGORY_TAXONOMY;
