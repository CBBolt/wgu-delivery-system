class HashTable:
    def __init__(self, size=10):
        # Initial table with empty lists (buckets)
        self.size = size
        self.table = [[] for _ in range(size)]
    
    def _hash(self, key):
        # Basic hash function: hash key and take modulus with table size
        return hash(key) % self.size
    
    def insert(self, key, value):
        # Get the index in the table where the key-value pair should be stored
        index = self._hash(key)
        # If the key already exists, update the value
        for idx, (k, v) in enumerate(self.table[index]):
            if k == key:
                self.table[index][idx] = (key, value)
                return
        # Otherwise, add the new key-value pair
        self.table[index].append((key, value))
    
    def get(self, key):
        # Find the value for the given key
        index = self._hash(key)
        for k, v in self.table[index]:
            if k == key:
                return v
        # If key is not found
        raise KeyError(f"Key '{key}' not found")
    
    def remove(self, key):
        # Remove the key-value pair from the table
        index = self._hash(key)
        for idx, (k, v) in enumerate(self.table[index]):
            if k == key:
                del self.table[index][idx]
                return
        # If key is not found
        raise KeyError(f"Key '{key}' not found")
    
    def __contains__(self, key):
        # Check if the key is in the hash table
        try:
            self.get(key)
            return True
        except KeyError:
            return False
    
    def __repr__(self):
        # String representation of the hash table
        return "{" + ", ".join([f"{k}: {v}" for bucket in self.table for k, v in bucket]) + "}"
    
    def __iter__(self):
        # Allow iteration over the hash table (key-value pairs)
        for bucket in self.table:
            for _, v in bucket:
                yield v # Only return the values