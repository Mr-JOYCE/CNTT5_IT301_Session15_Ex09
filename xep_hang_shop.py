"""Bảng xếp hạng shop theo điểm đánh giá trên Lazada."""


def normalize(code):
    """Có sẵn. Bỏ khoảng trắng hai đầu, đổi sang chữ hoa."""
    return code.strip().upper()


def is_valid_code(code):
    """Có sẵn. Mã shop hợp lệ: SL và đúng 3 chữ số, ví dụ SL101."""
    return len(code) == 5 and code[:2] == "SL" and code[2:].isdigit()


def _is_valid_rating(rating):
    """Kiểm tra điểm đánh giá là số trong đoạn [0, 5] (loại trừ bool)."""
    return not isinstance(rating, bool) and isinstance(rating, (int, float)) and 0 <= rating <= 5


def _comes_before(a, b):
    """True nếu cặp (mã, điểm) a đứng trước b: điểm cao trước, cùng điểm thì mã nhỏ trước."""
    return a[1] > b[1] or (a[1] == b[1] and a[0] < b[0])


class SellerRanking:
    def __init__(self):
        # _board luôn giữ ở trạng thái đã xếp; _ratings giúp kiểm tra tồn tại & lấy điểm cũ trong O(1)
        self._board = []
        self._ratings = {}

    def _insert_entry(self, entry):
        """Chèn một cặp (mã, điểm) vào đúng vị trí bằng một lượt Insertion sort (O(n))."""
        self._board.append(entry)
        j = len(self._board) - 2
        while j >= 0 and _comes_before(entry, self._board[j]):
            self._board[j + 1] = self._board[j]
            j -= 1
        self._board[j + 1] = entry

    def add(self, code, rating):
        """Thêm shop mới với điểm rating (0 đến 5); trả về thông báo."""
        clean_code = normalize(code)
        if not is_valid_code(clean_code):
            return f"Mã không hợp lệ: {clean_code}"
        if not _is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"
        if clean_code in self._ratings:
            return f"Shop đã có: {clean_code}"

        self._ratings[clean_code] = rating
        self._insert_entry((clean_code, rating))
        return f"Đã thêm {clean_code}: {rating} sao"

    def update(self, code, rating):
        """Đổi điểm của shop đã có, giữ bảng đúng thứ tự; trả về thông báo."""
        if not _is_valid_rating(rating):
            return f"Điểm không hợp lệ: {rating}"
        clean_code = normalize(code)
        if clean_code not in self._ratings:
            return f"Không có shop {clean_code}"

        old_rating = self._ratings[clean_code]
        # Gỡ shop cũ khỏi _board trước khi chèn lại (tránh trùng và giữ phần còn lại đã xếp)
        for pos, (item_code, _) in enumerate(self._board):
            if item_code == clean_code:
                self._board.pop(pos)
                break

        self._ratings[clean_code] = rating
        self._insert_entry((clean_code, rating))
        return f"Đã cập nhật {clean_code}: {old_rating} -> {rating} sao"

    def top(self, k):
        """List k dòng đầu bảng dạng "1. SL103 4.9 sao"; k <= 0 trả về []."""
        if k <= 0:
            return []
        return [
            f"{rank}. {code} {rating} sao"
            for rank, (code, rating) in enumerate(self._board[:k], start=1)
        ]

    def rank_of(self, code):
        """Thông báo hạng của shop dạng "SL103 đứng thứ 2/4"."""
        clean_code = normalize(code)
        if clean_code not in self._ratings:
            return f"Không có shop {clean_code}"
        for rank, (item_code, _) in enumerate(self._board, start=1):
            if item_code == clean_code:
                return f"{clean_code} đứng thứ {rank}/{len(self._board)}"
        return f"Không có shop {clean_code}"


if __name__ == "__main__":
    ranking = SellerRanking()
    for code, rating in (("SL101", 4.6), ("SL102", 4.9), (" sl103 ", 4.6), ("SL1A4", 4.0),
                         ("SL104", 5.3), ("SL101", 3.0), ("SL105", 3.8)):
        print(ranking.add(code, rating))
    print("\n".join(ranking.top(3)))
    print(ranking.update("SL105", 4.95))
    print(ranking.update("SL999", 4.0))
    print(ranking.rank_of("sl103"), "|", ranking.rank_of("SL105"))
    print(ranking.top(0), len(ranking.top(10)))
