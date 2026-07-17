import React from 'react';
import { Tag, TagCloseButton, TagLabel } from '@chakra-ui/react';

const FilterChip = ({ label, value, onRemove }) => (
  <Tag colorScheme="red" variant="subtle" size="md">
    <TagLabel>
      {label}: {value}
    </TagLabel>
    {onRemove && <TagCloseButton aria-label={`Remover filtro ${label}`} onClick={onRemove} />}
  </Tag>
);

export default FilterChip;
