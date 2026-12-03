"""Hand-written math items (mostly statistics concepts that don't suit templates)."""
from qlib import Q

PSD = "Problem-Solving and Data Analysis"
INF = "Inference from sample statistics and margin of error"
EVAL = "Evaluating statistical claims: observational studies and experiments"


def m(skill, diff, prompt, choices, answer, expl):
    return Q("math", PSD, skill, diff, prompt, expl, choices=choices, answer=answer)


ITEMS = [
    m(EVAL, 2, "A researcher wants to estimate the average number of hours students at a large high school spend on homework each week. Which sampling method is most likely to produce an unbiased estimate?",
      ["Randomly selecting 150 students from a list of all students at the school", "Surveying the first 150 students who arrive at the library after school", "Surveying 150 students in advanced math classes", "Asking for volunteers through the school's study club"], 0,
      "A random sample from the whole population gives every student an equal chance of selection. The other methods target groups likely to differ from the typical student (library users, advanced students, club members)."),
    m(INF, 2, "A random sample of 400 voters in a city found that 56% support a new park, with a margin of error of 4 percentage points. Which conclusion is most appropriate?",
      ["The percentage of all voters in the city who support the park is plausibly between 52% and 60%.", "Exactly 56% of all voters in the city support the park.", "Between 52% and 60% of the 400 sampled voters support the park.", "The park will definitely be approved by a majority of voters in every neighborhood."], 0,
      "A margin of error gives a plausible range for the population value: 56% ± 4% → 52% to 60%. The sample percentage itself is known exactly (56%), and the result says nothing certain about each neighborhood."),
    m(EVAL, 3, "In a study, 500 adults were asked how many cups of coffee they drink per day and were also given a memory test. Adults who drank more coffee tended to score higher. Which conclusion is best supported?",
      ["There is an association between coffee consumption and memory scores among adults similar to those studied.", "Drinking more coffee causes memory scores to improve.", "Coffee has no effect on memory.", "All adults who drink coffee have good memories."], 0,
      "This is an observational study, not an experiment with random assignment, so it can show an association but not cause and effect."),
    m(EVAL, 3, "A company randomly assigned 200 volunteers to use either a new sleep app or no app for a month. Those using the app reported significantly more sleep on average. To which group can the results be generalized?",
      ["Only to people similar to the volunteers, and the app can be said to cause the difference for them", "To all adults, and the app causes more sleep for everyone", "To no one, because volunteers were used", "To all adults, but no cause-and-effect conclusion is possible"], 0,
      "Random assignment supports a cause-and-effect conclusion, but because participants were volunteers (not a random sample of all adults), the results generalize only to people like them."),
    m(INF, 2, "Two random samples estimate the mean height of the same species of plant. Sample A has 50 plants and Sample B has 500 plants, and both used the same method. Which is most likely true?",
      ["Sample B's estimate has a smaller margin of error.", "Sample A's estimate has a smaller margin of error.", "Both estimates have the same margin of error.", "Sample B's mean must be larger than Sample A's."], 0,
      "Larger random samples produce less variability in estimates, so the margin of error is smaller."),
    m("One-variable data: distributions and measures of center and spread", 2,
      "Data set A consists of 10, 20, 30, 40, 50. Data set B consists of 28, 29, 30, 31, 32. Which statement is true?",
      ["The data sets have the same mean, but data set A has a larger standard deviation.", "The data sets have the same mean and the same standard deviation.", "Data set B has a larger mean than data set A.", "Data set B has a larger standard deviation than data set A."], 0,
      "Both means are 30. Data set A's values are much more spread out from 30, so its standard deviation is larger."),
    m("One-variable data: distributions and measures of center and spread", 2,
      "The salaries of 9 employees at a small business have a mean of $52,000 and a median of $48,000. The owner's salary of $70,000 is added to the data set. Which must be true?",
      ["The mean increases.", "The median decreases.", "The mean decreases.", "The range decreases."], 0,
      "Adding a value greater than the current mean ($70,000 > $52,000) always increases the mean. The median and range may or may not change, but cannot decrease."),
    m("Two-variable data: models and scatterplots", 2,
      "A line of best fit for data relating the age of a car, in years, and its value, in dollars, is y = −1,850x + 24,000. What does −1,850 represent?",
      ["The predicted decrease in the car's value, in dollars, for each additional year of age", "The predicted value of a new car, in dollars", "The age at which the car is worth nothing", "The actual value of every car after one year"], 0,
      "The slope is the predicted change in y (value) per one-unit increase in x (age). A negative slope of 1,850 means a predicted $1,850 decrease each year."),
    m("Two-variable data: models and scatterplots", 1,
      "In a scatterplot of hours of sunlight per day and daily ice cream sales, the points rise from left to right and lie close to a line. Which best describes the relationship?",
      ["A strong positive linear association", "A strong negative linear association", "A weak negative association", "No association"], 0,
      "Points rising left to right indicate a positive association; points close to a line indicate a strong linear relationship."),
    m("Probability and conditional probability", 2,
      "A bag contains 5 red, 3 blue, and 2 green marbles. One marble is selected at random. What is the probability that it is not blue?",
      ["7/10", "3/10", "1/2", "3/7"], 0,
      "There are 10 marbles, and 7 are not blue (5 red + 2 green), so the probability is 7/10."),
]
