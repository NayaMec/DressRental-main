import React from 'react';
import { Button, Wrap, WrapItem } from '@chakra-ui/react';

const SizeSelector = ({ options = [], value, onChange }) => (
  <Wrap>
    {options.map(option => {
      const selected = option.value === value;
      return (
        <WrapItem key={option.value}>
          <Button
            size="sm"
            variant={selected ?'solid' : 'outline'}
            colorScheme="blue"
            onClick={() => onChange(option.value)}
          >
            {option.label}
          </Button>
        </WrapItem>
      );
    })}
  </Wrap>
);

export default SizeSelector;
