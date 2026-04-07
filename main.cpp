// GreedySnake simulation per problem 2376
#include <bits/stdc++.h>
using namespace std;

struct Pos { int r, c; };

int main() {
    ios::sync_with_stdio(false);
    cin.tie(nullptr);

    int H, W;
    if (!(cin >> H >> W)) return 0;
    string line;
    vector<string> base(H);
    Pos head{-1,-1};
    // Read map and locate head.
    for (int i = 0; i < H; ++i) {
        cin >> line;
        base[i] = line;
        for (int j = 0; j < W; ++j) {
            if (base[i][j] == '@') {
                head = {i, j};
                base[i][j] = '.'; // clear to base; snake managed separately
            } else if (base[i][j] == 'o') {
                // Not expected initially (length 1), but clear if present.
                base[i][j] = '.';
            }
        }
    }
    char init_dir_ch;
    cin >> init_dir_ch;

    auto dir_from_char = [](char ch) {
        switch (ch) {
            case 'U': return pair<int,int>{-1, 0};
            case 'D': return pair<int,int>{ 1, 0};
            case 'L': return pair<int,int>{ 0,-1};
            case 'R': return pair<int,int>{ 0, 1};
        }
        return pair<int,int>{0,0};
    };
    auto is_opposite = [](pair<int,int> a, pair<int,int> b) {
        return a.first == -b.first && a.second == -b.second;
    };

    pair<int,int> cur_dir = dir_from_char(init_dir_ch);

    deque<Pos> snake; // front is head, back is tail
    snake.push_front(head);
    // Occupancy set for body segments (includes head).
    vector<vector<int>> occ(H, vector<int>(W, 0));
    occ[head.r][head.c] = 1;

    auto print_map = [&](int round_no) {
        cout << "Round: " << round_no << "\n";
        for (int i = 0; i < H; ++i) {
            for (int j = 0; j < W; ++j) {
                // Draw priority: head, body, food '*', wall '#', empty '.'
                if (snake.front().r == i && snake.front().c == j) {
                    cout << '@';
                } else {
                    bool body_here = false;
                    for (size_t k = 1; k < snake.size(); ++k) {
                        if (snake[k].r == i && snake[k].c == j) { body_here = true; break; }
                    }
                    if (body_here) cout << 'o';
                    else cout << base[i][j];
                }
            }
            cout << "\n";
        }
    };

    auto in_bounds = [&](int r, int c){ return r>=0 && r<H && c>=0 && c<W; };

    string instr;
    int rounds = 0;
    bool alive = true;
    while (alive && (cin >> instr)) {
        if (instr.empty()) continue;
        char ch = instr[0];
        if (ch != 'N') {
            pair<int,int> nd = dir_from_char(ch);
            if (is_opposite(nd, cur_dir)) {
                // Immediate death on reverse direction
                alive = false;
                break;
            }
            cur_dir = nd;
        }
        // Attempt to move one step
        Pos cur = snake.front();
        Pos nxt{cur.r + cur_dir.first, cur.c + cur_dir.second};
        // Bounds check
        if (!in_bounds(nxt.r, nxt.c)) { alive = false; break; }
        // Wall check
        if (base[nxt.r][nxt.c] == '#') { alive = false; break; }
        bool eats = (base[nxt.r][nxt.c] == '*');
        // Body collision check: allow stepping onto tail only if not eating
        bool hit_body = false;
        if (occ[nxt.r][nxt.c]) {
            Pos tail = snake.back();
            if (!( !eats && nxt.r == tail.r && nxt.c == tail.c )) {
                hit_body = true;
            }
        }
        if (hit_body) { alive = false; break; }
        // Move: add new head
        snake.push_front(nxt);
        occ[nxt.r][nxt.c] = 1;
        if (eats) {
            // Consume food, keep tail, remove food from base
            base[nxt.r][nxt.c] = '.';
        } else {
            // Remove tail
            Pos tail = snake.back();
            occ[tail.r][tail.c] = 0;
            snake.pop_back();
        }
        ++rounds;
        print_map(rounds);
    }

    cout << "Game Over\n";
    int score = (int)snake.size() + rounds;
    cout << "Score: " << score << "\n";
    return 0;
}
