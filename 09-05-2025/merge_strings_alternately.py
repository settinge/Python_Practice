#You are given two strings word1 and word2. 
# Merge the strings by adding letters in alternating order, starting with word1. 
# If a string is longer than the other, append the additional letters onto the end of the merged string.
# word1 = "abc"
# word2 = "pqr"
# output = "apbqcr"
word1 = "abcd"
word2 = "pq"
output = "apbqcd"

merged_word = ""
if len(word1) == len(word2):
    for i in range(0,len(word1)):
        merged_word += word1[i] + word2[i]
elif len(word1)!=len(word2):
    length_diff = abs(len(word1)-len(word2))
    if len(word1) < len(word2):
        min_len = len(word1)
        long_word = word2
    else:
        min_len = len(word2)
        long_word = word1

    for i in range(0,min_len):
        merged_word+= word1[i] + word2[i]
    merged_word+=long_word[-length_diff:]


if merged_word == output:
    print("success")
else:
    print(f"failed -merged_word is {merged_word} and output is {output}")


