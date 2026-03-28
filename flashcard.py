#!/usr/bin/env python3
"""flashcard - CLI flashcard system with spaced repetition (SM-2)."""
import sys, json, os, datetime, random
DB=os.path.expanduser("~/.flashcards.json")
def load(): return json.load(open(DB)) if os.path.exists(DB) else {"decks":{"default":[]}}
def save(data): json.dump(data,open(DB,"w"),indent=2)
def add(front, back, deck="default"):
    d=load()
    if deck not in d["decks"]: d["decks"][deck]=[]
    d["decks"][deck].append({"front":front,"back":back,"ease":2.5,"interval":1,"reps":0,"due":str(datetime.date.today())})
    save(d); print(f"Added: {front}")
def review(deck="default"):
    d=load(); today=str(datetime.date.today())
    cards=[c for c in d["decks"].get(deck,[]) if c["due"]<=today]
    if not cards: print("No cards due!"); return
    random.shuffle(cards); print(f"{len(cards)} cards due\n")
    for card in cards:
        print(f"Q: {card['front']}"); input("  [Press Enter to reveal]")
        print(f"A: {card['back']}")
        q=input("  Rate (1-5): ").strip()
        try: q=int(q)
        except: q=3
        if q>=3:
            card["reps"]+=1
            if card["reps"]==1: card["interval"]=1
            elif card["reps"]==2: card["interval"]=6
            else: card["interval"]=int(card["interval"]*card["ease"])
            card["ease"]=max(1.3,card["ease"]+0.1-0.08*(5-q)-0.02*(5-q)**2)
        else: card["reps"]=0; card["interval"]=1
        card["due"]=str(datetime.date.today()+datetime.timedelta(days=card["interval"]))
        print(f"  Next review: {card['due']}\n")
    save(d)
def stats(deck="default"):
    d=load(); cards=d["decks"].get(deck,[]); today=str(datetime.date.today())
    due=sum(1 for c in cards if c["due"]<=today)
    print(f"Deck: {deck} | Cards: {len(cards)} | Due: {due}")
    if cards:
        avg_ease=sum(c["ease"] for c in cards)/len(cards)
        print(f"Avg ease: {avg_ease:.2f} | Avg interval: {sum(c['interval'] for c in cards)/len(cards):.0f}d")
if __name__=="__main__":
    if len(sys.argv)<2: stats(); sys.exit(0)
    cmd=sys.argv[1]
    if cmd=="add": add(sys.argv[2],sys.argv[3])
    elif cmd=="review": review()
    elif cmd=="stats": stats()
    elif cmd=="list":
        d=load()
        for c in d["decks"].get("default",[]): print(f"  {c['front']} → {c['back']} (due: {c['due']})")
