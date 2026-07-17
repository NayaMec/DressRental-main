import React from 'react';
import { Button, Flex, Input, InputGroup, InputLeftElement, Stack } from '@chakra-ui/react';
import { FaSearch, FaSlidersH } from 'react-icons/fa';
import FilterChip from './FilterChip';

const FilterBar = ({
  search,
  searchPlaceholder = 'Pesquisar...',
  onSearchChange,
  onSearchSubmit,
  filters,
  activeChips = [],
  onClear
}) => (
  <Stack
    bg="surface.card"
    border="1px solid"
    borderColor="gray.200"
    borderRadius="lg"
    boxShadow="card"
    p={4}
    spacing={4}
  >
    <Flex as="form" gap={3} wrap="wrap" onSubmit={onSearchSubmit}>
      <InputGroup maxW="320px" size="sm">
        <InputLeftElement pointerEvents="none" color="text.secondary">
          <FaSearch />
        </InputLeftElement>
        <Input
          value={search}
          placeholder={searchPlaceholder}
          onChange={event => onSearchChange(event.target.value)}
        />
      </InputGroup>
      {filters}
      {onClear && (
        <Button leftIcon={<FaSlidersH />} size="sm" variant="outline" colorScheme="blue" onClick={onClear}>
          Limpar filtros
        </Button>
      )}
    </Flex>
    {activeChips.length > 0 && (
      <Flex gap={2} wrap="wrap">
        {activeChips.map(chip => (
          <FilterChip key={chip.key || `${chip.label}-${chip.value}`} {...chip} />
        ))}
      </Flex>
    )}
  </Stack>
);

export default FilterBar;
