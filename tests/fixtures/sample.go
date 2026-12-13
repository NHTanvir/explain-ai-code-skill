package store

import "errors"

const MaxItems = 100

type Store struct {
	items map[string]string
}

func NewStore() *Store {
	return &Store{items: map[string]string{}}
}

func (s *Store) Get(key string) (string, error) {
	v, ok := s.items[key]
	if !ok {
		return "", errors.New("missing")
	}
	return v, nil
}
