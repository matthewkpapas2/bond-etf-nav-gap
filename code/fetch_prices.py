"""Unadjusted daily closes from Yahoo Finance (auto_adjust=False) -> data/prices_yahoo_close.csv"""
import yfinance as yf
px = yf.download(["LQD", "HYG", "AGG", "TLT"], start="2018-01-01", auto_adjust=False, progress=False)["Close"]
px[["LQD", "HYG", "AGG", "TLT"]].round(4).to_csv("data/prices_yahoo_close.csv", index_label="date")
