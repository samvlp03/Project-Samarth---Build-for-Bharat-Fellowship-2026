# model/qa_system.py
import pandas as pd
import numpy as np
import re
import matplotlib.pyplot as plt
from io import BytesIO
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


class QASystem:
    def __init__(self, crop_csv, rain_csv):
        self.crop_csv = crop_csv
        self.rain_csv = rain_csv
        self.crop_df = None
        self.rain_df = None
        self.vectorizer = None
        self.corpus = None
        self.vectors = None

    def load_data(self):
        """Load and clean the datasets."""
        self.crop_df = pd.read_csv(self.crop_csv)
        self.rain_df = pd.read_csv(self.rain_csv)
        self.crop_df.columns = [c.strip() for c in self.crop_df.columns]
        self.rain_df.columns = [c.strip() for c in self.rain_df.columns]

    def build(self):
        """Build TF-IDF index for semantic fallback."""
        self.load_data()
        crop_texts = self.crop_df.astype(str).agg(" | ".join, axis=1).tolist()
        rain_texts = self.rain_df.astype(str).agg(" | ".join, axis=1).tolist()
        self.corpus = crop_texts + rain_texts
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.vectors = self.vectorizer.fit_transform(self.corpus)
        print("✅ Model built with both crop & rainfall datasets!")

    # ---------- Query Type Detection ---------- #
    def _parse_query(self, query):
        q = query.lower()
        if any(k in q for k in ["correlation", "relation", "impact", "effect", "compare", "trend"]):
            return "correlation"
        if any(k in q for k in ["rain", "rainfall", "monsoon"]):
            return "rain"
        return "crop"

    # ---------- Structured Parsers ---------- #
    def _structured_crop_query(self, query):
        year = re.findall(r"(19|20)\d{2}", query)
        crop_name = None
        for name in self.crop_df["Crop"].dropna().unique():
            if str(name).lower() in query.lower():
                crop_name = name
                break
        metric = None
        for m in ["production", "area", "yield"]:
            if m in query.lower():
                metric = m
                break
        return {"year": year[-1] if year else None, "crop": crop_name, "metric": metric}

    def _structured_rain_query(self, query):
        month = None
        months = ["January","February","March","April","May","June","July","August",
                  "September","October","November","December"]
        for m in months:
            if m.lower() in query.lower():
                month = m
                break
        year = re.findall(r"(19|20)\d{2}", query)
        return {"month": month, "year": year[-1] if year else None}

    # ---------- Structured Answer Generator ---------- #
    def _answer_structured(self, query_type, parsed):
        if query_type == "crop":
            return self._answer_structured_crop(parsed)
        return self._answer_structured_rain(parsed)

    def _answer_structured_crop(self, parsed):
        df = self.crop_df.copy()
        if parsed["crop"]:
            df = df[df["Crop"].astype(str).str.lower() == parsed["crop"].lower()]
        if parsed["year"]:
            df = df[df.astype(str).apply(lambda r: parsed["year"] in "|".join(r.values), axis=1)]
        if parsed["metric"]:
            col = next((c for c in df.columns if parsed["metric"] in c.lower()), None)
            if col:
                vals = pd.to_numeric(df[col], errors="coerce").dropna()
                return f"Average {parsed['metric']} of {parsed['crop']} in {parsed['year']}: {vals.mean():.2f}", df.head(5)
        return None, None

    def _answer_structured_rain(self, parsed):
        df = self.rain_df.copy()
        if parsed["month"]:
            col = next((c for c in df.columns if parsed["month"][:3].lower() in c.lower()), None)
            if col:
                vals = pd.to_numeric(df[col], errors="coerce").dropna()
                return f"Average rainfall in {parsed['month']}: {vals.mean():.2f} mm", df.head(5)
        return None, None

    # ---------- Correlation Analyzer ---------- #
    def _analyze_correlation(self, query):
        """Detect and visualize rainfall vs crop yield correlation."""
        crop_name = None
        for name in self.crop_df["Crop"].dropna().unique():
            if str(name).lower() in query.lower():
                crop_name = name
                break

        if not crop_name:
            return {"answer": "Could not detect crop name for correlation analysis.", "plot": None}

        crop_df = self.crop_df[self.crop_df["Crop"].astype(str).str.lower() == crop_name.lower()]
        if "Year" not in crop_df.columns:
            year_col = next((c for c in crop_df.columns if "year" in c.lower()), None)
        else:
            year_col = "Year"

        # Simplify yearly grouping
        crop_df = crop_df.groupby(year_col).agg({"Production": "sum"}).reset_index()
        rain_df = self.rain_df.groupby("YEAR").agg({"ANNUAL": "mean"}).reset_index()

        # Merge
        merged = pd.merge(crop_df, rain_df, left_on=year_col, right_on="YEAR", how="inner")
        if merged.empty:
            return {"answer": "No overlapping years found for correlation analysis.", "plot": None}

        corr = merged["Production"].corr(merged["ANNUAL"])

        # Create plot
        fig, ax1 = plt.subplots(figsize=(7, 4))
        ax1.plot(merged[year_col], merged["Production"], marker="o", label="Crop Production (tons)")
        ax1.set_ylabel("Production", color="green")
        ax2 = ax1.twinx()
        ax2.plot(merged[year_col], merged["ANNUAL"], color="blue", marker="x", label="Rainfall (mm)")
        ax2.set_ylabel("Rainfall (mm)", color="blue")
        plt.title(f"{crop_name}: Rainfall vs Production Trend (Corr={corr:.2f})")
        plt.tight_layout()

        buf = BytesIO()
        plt.savefig(buf, format="png")
        buf.seek(0)
        plt.close(fig)

        return {
            "answer": f"The correlation between rainfall and {crop_name} production is {corr:.2f}.",
            "plot": buf,
            "data": merged.to_dict(orient="records")
        }

    # ---------- Fallback Retrieval ---------- #
    def _retrieval_fallback(self, query, topk=5):
        q_vec = self.vectorizer.transform([query])
        sims = cosine_similarity(q_vec, self.vectors).flatten()
        idx = np.argsort(-sims)[:topk]
        results = []
        for i in idx:
            src = "crop" if i < len(self.crop_df) else "rain"
            row = (self.crop_df.iloc[i] if src == "crop" else self.rain_df.iloc[i - len(self.crop_df)])
            results.append({"score": float(sims[i]), "type": src, "row": row.to_dict()})
        return results

    # ---------- Main Answer Entry ---------- #
    def answer(self, query):
        qtype = self._parse_query(query)
        if qtype == "correlation":
            return self._analyze_correlation(query)

        parsed = (self._structured_crop_query(query) if qtype == "crop" else self._structured_rain_query(query))
        answer, df = self._answer_structured(qtype, parsed)
        if answer:
            return {"answer": answer, "method": "structured", "source": df.to_dict(orient="records")}
        else:
            retrieved = self._retrieval_fallback(query)
            return {"answer": "Top relevant data found below:", "method": "retrieval", "source": retrieved}
