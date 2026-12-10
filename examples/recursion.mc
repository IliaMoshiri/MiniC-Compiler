int sum_to(int n) {
    if (n <= 0) {
        return 0;
    }
    return n + sum_to(n - 1);
}

int main() {
    int total = sum_to(4);
    print total;
    return 0;
}