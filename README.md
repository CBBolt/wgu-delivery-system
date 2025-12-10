# WGU Delivery System

Just a simple Python project that I made for an assignment with the below restrictions:

- Deliver all packages (following notes and deadlines) in less than 140 miles
- 40 packages
- Trucks can only carry 16 packages at once
- Trucks must have one driver
- There are 3 trucks and 2 drivers

I was provided a lookup table of distances and CSV file with all the packages and their information (included in the data folder).

I also needed to implement my own hash table class (not using the built in dictionary class which I faild to realize at first) and using a self adusting algorithm. I used a greedy nearest neighbor algorithm and that worked well.

I did struggle a bit with this assignment mainly because of how many moving parts there were between managing miles and all the package notes and deliveries. I had to be sure that packages weren't delievered before they were available and that they made it to their deadlines on time. I got very close a couple of times and had to "hack" my way over the finish line due to how inefficient my approach was. If I was to do this again I would definitely work on the algorithm first, then add all the package requirements. I would also work on automating the package assignments and truck / driver loadouts as the whole program really only works for this scenario. It could be expanded, I would just need to do some more work on it.

Overall, I felt pretty accomplished with everything I did and felt overall satisfied with the solution I came up with. Perfect, no, but I was going for completion rather than a fool proof solution.
