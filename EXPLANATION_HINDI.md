# Samjho: kya banaya aur kyu

## Problem
Lakhon labels ki stream aati hai (jaise server logs). Wo labels chahiye jo n/k se ZYADA baar aaye.
n = total items, k = hum choose karte hain. k=100 matlab "1% se zyada".

## Method 1: Exact hash map (baseline)
Har label ka counter rakho. Simple aur sahi, par memory distinct labels (d) ke saath badhti hai.

## Method 2: Misra-Gries
Sirf k-1 counters. Har item par:
1. Label pehle se hai -> +1
2. Nahi hai, jagah khali hai -> add karo, count 1
3. Jagah nahi -> sab counters -1, jo 0 ho gaye unhe hatao (naya item bhi chhod do)

Analogy: voting mein k alag-alag log ek saath cancel ho jaate hain. Jiske n/k se zyada votes hain,
wo poora cancel ho hi nahi sakta.

## Pass 2 (verification) kyu?
Pass 1 sirf "candidates" deta hai. Kuch galat bhi ho sakte hain. Dobara stream padh kar
candidates ko exactly gino.

## Example: A A B C A D A E A B, k=3
End mein candidates A=3, B=1. Asli count A=5, B=2. Threshold 10/3 = 3.33. Answer sirf A.

## Files
- heavy_hitters.py: exact_heavy_hitters, misra_gries, verify, mg_heavy_hitters
- main.py: file padhta hai (ek line = ek label), result print karta hai
- test_heavy_hitters.py: 3000 random tests + file cases + galat input
- run_benchmarks.py: 5 tarah ki streams, time (7 baar, median) aur memory
- make_graphs.py: 3 graphs

## Results ka matlab
- Memory: Misra-Gries bahut kam (all-unique 10 lakh items par lagbhag 15 KiB vs 77,000+ KiB)
- Speed: Misra-Gries hamesha fast NAHI. Skewed data par 2x se zyada slow (do passes)
- Sab configurations mein dono ka final answer same

## Viva questions
Q. Hash map kyu? A. Har item par lookup+update chahiye, average O(1).
Q. Kitne counters aur kyu k-1? A. n/k se zyada wale labels maximum k-1 hi ho sakte hain.
Q. Guarantee kya hai? A. f - n/k <= estimate <= f. Koi heavy hitter miss nahi hota.
Q. Proof? A. Har decrement round k occurrences hataata hai, to rounds <= n/k.
Q. Decrement loop O(k) hai, total O(n*k) kyu nahi? A. Wo n/k se zyada baar nahi chalta: (n/k)*k = O(n) amortised.
Q. False positive aa sakta hai? A. Haan, isliye verification. Example: a a a b, k=3 mein b.
Q. False negative? A. Candidates mein nahi aa sakta.
Q. c*k > n kyu, c > n/k kyu nahi? A. Float rounding se bachne ke liye.
Q. Exactly n/k wala? A. Report nahi hota, rule strict (>) hai.
Q. Stream order badle to? A. Candidates badal sakte hain, verified answer nahi.
Q. Limitation? A. Verification ke liye data dobara padhna padta hai.
Q. Exact kab better? A. Jab distinct labels kam hon ya har label ka count chahiye.
Q. Worst case? A. Bahut hash collisions hon to exact O(n*d), Misra-Gries O(n*k).
Q. Memory kaise naapi? A. tracemalloc peak (Python allocations, poora process nahi).
