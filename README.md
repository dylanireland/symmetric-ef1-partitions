# Symmetric EF1 partitions: uniqueness and random instances

By Dylan Ireland, December 2026. Not peer reviewed. Corrections are welcome: please open an issue.

Pack a number of goods into boxes, one box for each person, before anybody knows who will get which box. When is
this fair to everybody? C. Johnston and A. M. Kazachkov [1] studied a precise version of this question in 2024 and
stated three conjectures. The paper in this repository, [paper.tex](paper.tex), settles the first two of them.

The paper is on Hexagon: [hexagon:2612.10741](https://hexagonmath.org/2612.10741).

## The rule

Every person gives every good a number, its value for this person. The value of a box is the sum of the values of its
goods. A packing is called symEF1 (symmetrically envy-free up to one good) if the following holds for every person
and for any two boxes X and Y: for this person, X is worth at least as much as Y without its best good.

So whoever gets whichever box, nobody envies another box any more once its best good has been taken out.

## An example with only one solution

Three people and six goods. Everybody wants three of the goods, which are worth 1 to them. The others are worth 0.

|          | a | b | c | d | e | f |
| -------- | - | - | - | - | - | - |
| person 1 | 1 | 0 | 0 | 0 | 1 | 1 |
| person 2 | 0 | 1 | 0 | 1 | 0 | 1 |
| person 3 | 0 | 0 | 1 | 1 | 1 | 0 |

The boxes {a, d}, {b, e}, {c, f} are symEF1, since every box is worth 1 to everybody. No other packing is. If two of the
three goods that a person wants were in the same box, then some other box would have none of them, and 0 is less than 1.
So the three goods that a person wants are in three different boxes. Therefore d, e and f are in three different boxes:
person 3 separates d from e, person 2 separates d from f, and person 1 separates e from f. Person 1 also separates a from e and
f, so a has to be with d. In the same way b has to be with e, and c with f.

## The questions and the answers

1. Take more goods than people, and let no two goods be equal in the eyes of everybody. If there is a symEF1 packing, are
   there always at least two? (Conjecture 22 in [1])

   Yes for two people and at least four goods. No in all other cases: for three or more people and every larger
   number of goods there is an example with exactly one symEF1 packing.

2. Let all values be random, and let the number of goods grow. Does the probability that there is a symEF1 packing tend
   to 1? (Conjecture 23 in [1])

   Yes. The probability that there is none decreases exponentially fast, for random whole numbers from 0 to M and
   for random numbers between 0 and 1.

3. How many symEF1 packings do two people have at least? (Asked in the first version of the paper, answered in January 2027)

   For m goods, at least 2^(m-2) / (m(m-1)), so the number grows exponentially with m. The exact order of the least number is open.

The third conjecture is still open for small numbers of people. It says that n - 1 goods are always enough if more than one
good may be taken out of a box.

## The ideas of the proofs

- For three or more people and up to twice as many goods the examples are like the one above: the goods come in pairs,
  and each person wants exactly one good of every pair. For more goods, tiny goods are added to an example that is made in
  such a way that all tiny goods have to go into the same box.
- For two people, write the goods of each person in order and join the first with the second, the third with the fourth, and so
  on. Kyropoulou, Suksompong and Voudouris [3] used the resulting graph to show that two people always have a symEF1 packing. If the graph is a
  single cycle, one can change this packing along a part of the cycle, and one of three such changes is again symEF1.
- For many random goods, first divide most of them with a bounded error, and then repair the error with goods that only one
  person cares about.
- For the number of packings of two people, start with any packing into two boxes. By a theorem of Hobby and Rice one can exchange the
  two boxes on an interval of goods and then move at most two goods so that the result is symEF1. Only about 2m^2 packings lead to
  the same result.

## Check it

    python3 verify.py

This needs Python 3.8 or later and no other packages, and it takes about half a minute. The last line has to be CONFIRMED.
The program goes through all packings that could be symEF1 for the examples with three to six people and up to 13 goods. It
also follows the proof for two people in many examples with up to 25 goods. The two tables of the paper are in
instances.json.

    python3 second_check.py

This takes about ten seconds. It shares no code with the first program and fills the boxes one after the other instead of
placing the goods one after the other.

The programs only cover small cases. That the statements hold for all numbers of people and goods rests on the proofs, which
do not use them.

## Earlier work

- Johnston and Kazachkov [1] introduced the rule under this name and stated the conjectures. They proved
  for two people that there are at least two symEF1 packings of four goods, and that three goods can have only one.
- M. Kyropoulou, W. Suksompong and A. A. Voudouris [3] proved in 2019 that two people always have a symEF1 packing. They call it
  Exact1. Johnston and Kazachkov give a proof with the same graph.
- P. Manurangsi and W. Suksompong [2] studied the same rule for any numbers of people, boxes and goods to take out. Their results
  imply the third conjecture for large numbers of people.
- For two boxes, much more is known about how evenly random goods can be divided. See the paper for references.

How the work was made is stated in the Acknowledgments of the paper.

1. C. Johnston and A. M. Kazachkov, [Symmetrically fair allocations of indivisible goods](https://arxiv.org/abs/2406.13824),
   preprint, 2024.
2. P. Manurangsi and W. Suksompong, [Almost envy-freeness for groups: improved bounds via discrepancy
   theory](https://arxiv.org/abs/2105.01609), *Theoretical Computer Science* 930 (2022), 179-195.
3. M. Kyropoulou, W. Suksompong and A. A. Voudouris, [Almost envy-freeness in group resource
   allocation](https://arxiv.org/abs/1901.08463), *Theoretical Computer Science* 841 (2020), 110-123.

The paper has the full list of references.

## License and citation

Programs: MIT License. Paper, data and text: CC BY 4.0. See [LICENSE](LICENSE) and [LICENSE-TEXT.md](LICENSE-TEXT.md). To cite
this work, use [CITATION.cff](CITATION.cff) or the "Cite this repository" button on GitHub.
