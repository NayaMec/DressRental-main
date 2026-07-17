import React from 'react';
import { Button, Flex, Stack, Text } from '@chakra-ui/react';

const ColorPicker = ({ options = [], value, onChange }) => (
  <Flex gap={4} wrap="wrap">
    {options.map(option => {
      const selected = option.value === value;
      return (
        <Stack key={option.value} align="center" spacing={1}>
          <Button
            aria-label={option.label}
            minW={0}
            p={0}
            boxSize={8}
            rounded="full"
            bg={option.color}
            border="3px solid"
            borderColor={selected ?'brand.400' : option.borderColor || 'white'}
            boxShadow={selected ?'0 0 0 2px white, 0 0 0 4px #E95F6A' : 'sm'}
            _hover={{ transform: 'translateY(-1px)' }}
            onClick={() => onChange(selected ?'' : option.value)}
          />
          <Text fontSize="xs" color="text.secondary">
            {option.label}
          </Text>
        </Stack>
      );
    })}
  </Flex>
);

export default ColorPicker;
