int main() {
    final int limit = 3;
    int values[3] = {2, 4, 6};
    int total = 0;

    for (int i = 0; i < limit; i++) {
        total = total + values[i];
    }

    {
        bool total = true;
        print total;
    }

    print total;
    return 0;
}