#include <iostream>
#include <string>
#include <vector>

using namespace std;

int main() {
    // Expected answers for the mock test (5 questions)
    // 1: B (C++ was developed by Bjarne Stroustrup)
    // 2: C (Python uses indentation for blocks)
    // 3: A (HTML stands for Hyper Text Markup Language)
    // 4: D (CSS is used for styling)
    // 5: A (Time complexity of binary search is O(log n))
    vector<string> correct_answers = {"B", "C", "A", "D", "A"};
    
    int score = 0;
    string input;
    
    // Read 5 answers from standard input
    for (int i = 0; i < 5; ++i) {
        if (cin >> input) {
            if (input == correct_answers[i]) {
                score++;
            }
        } else {
             break; // Stop if not enough answers provided
        }
    }
    
    // Print the final score to standard output, which Flask will read
    cout << score << endl;
    
    return 0;
}
