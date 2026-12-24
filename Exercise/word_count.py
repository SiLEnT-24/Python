countries = ["India", "USA", "China", "Brazil", "Australia", "Italy",
 "Indonesia", "Iceland", "Ireland", "Germany"]

#count all the countries which are staring with "I"
#Also print all these countries as a list
#["India", "Italy", "Indonesia", "Iceland", "Ireland"]
counter = 0
output = []

for country in countries:
    if country.startswith("I"):
        counter += 1
        output.append(country)

print(counter)
print(output)