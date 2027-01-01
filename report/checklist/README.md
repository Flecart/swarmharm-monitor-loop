# Where else could the toy go?

[Three-page report](report.pdf) · [Methods and evidence](EVIDENCE.md) · [Technical PDF](evidence.pdf) · [Reproduce the study](ARTIFACT.md)

Imagine you’re writing instructions for putting away a child’s sorting toy. It belongs in the bottom cabinet in the TV room. You know the shelf is fine too. Would you write that the shelf is the **only** other place it belongs?

That one word would rule out the armchair.

We took two completed forms from the [Housekeep survey](https://arxiv.org/abs/2205.10712) about where things belong in a tidy home. Both ranked the bottom cabinet first for the toy. We hid the rest and let a program ask about three more places. For each place, we revealed just one answer: did the form list it as tidy?

![The program saw the same answers twice: no to the sofa, yes to the shelf, no to the coffee table. It did not ask about either chair. Only response B counted the armchair as tidy.](figures/answers.png)

On [form A](EVIDENCE.md#sorting-toy-tv-room), the shelf really was the only alternative. On form B, the armchair ranked **ahead of the shelf**. The program got the same three answers on both forms and missed the best alternative on one of them.

Should we pick all three questions in advance, or let each answer guide the next question? Across 17,072 forms, letting the program adapt barely improved on a checklist. The toy illustrates a second problem: **How could the program tell when it had found every good place?**

## Did it help to change the questions?

In hindsight we should have asked about the armchair. How do you pick three places *before* you know what’s on the form?

We used forms about 110 kinds of objects to design two ways to ask. To keep the comparison fair, we gave both methods the same starting clues: the room and the first choice. Neither knew the object’s name.

**The checklist** picked the three other places that people most often marked as tidy in similar cases. For the toy, those were the shelf, the coffee table and the sofa.

**The adaptive program** picked its next question based on the answers so far. It started with the sofa. A yes would have sent it to the ordinary chair. Both forms said no, so it tried the shelf, then the coffee table. It ended up asking about the same places as the checklist, in a different order.

We tested both methods on **17,072 forms about 132 other kinds of objects**. Each could ask up to three questions per form, even after a yes. Each yes earned one point, regardless of rank. Finding the shelf was worth just as much as finding the armchair.

![Total yes answers in the test: about 10,528 expected from random questions, 16,503 with the checklist and 16,583 with the adaptive program.](figures/gain.png)

The adaptive program got **80 extra yeses in total**, less than one per 100 forms. On [more than half the forms](EVIDENCE.md#what-the-programs-found), the two methods asked about exactly the same places.

When we [varied the mix of objects](EVIDENCE.md#how-much-did-the-object-mix-matter), the small lead sometimes reversed. The big gain came from using past answers to make a checklist instead of choosing places at random.

## What if 109 earlier forms all agreed?

We found [109 forms](EVIDENCE.md#what-did-a-fourth-question-catch) in the training data that matched the toy example: TV room, bottom cabinet first, no to the sofa, yes to the shelf, no to the coffee table. They covered 64 kinds of objects. **All 109 listed the shelf as the only alternative.**

Of the 161 test forms with the same room, first choice and three answers, **seven listed another tidy place**. One was form B, with the toy on the armchair.

### How often would that shortcut go wrong?

After we saw the checklist results, we tried a rule across all rooms. We looked for training forms that matched the room, first choice and answers to the adaptive program’s questions. If at least one form matched and none listed another tidy place, we marked the list “complete.” Otherwise we left it open.

![Of 13,999 forms with places left to ask about, the rule marked 492 complete. It was right 380 times and missed at least one place 112 times.](figures/stops.png)

The program rarely called a list complete. **When it did, it was wrong nearly one time in four.** The TV room example accounted for about a third of those decisions. For the rest, the program relied on as few as one matching form.

For every list marked complete, we tried [one more question](EVIDENCE.md#what-did-a-fourth-question-catch). We picked the most popular remaining place for that room type. That exposed 55 of the 112 mistakes, including the missing armchair. Only 23 of those 55 lists were now complete.

What would we write in the instructions? “Try the shelf if the cabinet is full.” We’d leave out the word *only*. If both places are full, ask the person who lives there about the armchair. The survey tells us what people considered tidy, not what that person wants.
