#include <assert.h>
#include <math.h>
#include <stddef.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void parse_input(char *seed, size_t *start, size_t *length) {
  scanf("Seed: %s\n", seed);
  scanf("Password start: %zu\n", start);
  scanf("Password length: %zu\n", length);
}

int get_group(size_t k) {
  size_t root = floor((1 + sqrt(1 + 8 * k)) / 2);
  return root - 1;
}

char *get_password(char *seed, size_t start, ssize_t length) {

  char *out = malloc(sizeof(char) * (length + 1));
  out[length] = 0;

  size_t seed_len = strlen(seed);

  int out_index = 0;
  for (size_t out_index = 0; out_index < length; out_index++) {
    size_t index = out_index + start - 1;
    while (index >= seed_len) {
      size_t generated_index = index - seed_len + 1;
      size_t n = get_group(generated_index - 1);
      size_t value = n * (n + 1) / 2;
      size_t shift = generated_index - value;
      size_t new_index = 2 * n - (shift - 1);
      index = new_index;
    }
    assert(index >= 0);
    out[out_index] = seed[index];
  }

  return out;
}

int main() {
  char seed[10];
  size_t start, length;
  parse_input(seed, &start, &length);

  char *password = get_password(seed, start, length);
  puts(password);
  free(password);

  password = get_password(seed, start + 100000000000000, length);
  puts(password);
  free(password);
}
