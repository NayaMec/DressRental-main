import React from 'react';
import { Box, Flex, Text } from '@chakra-ui/react';

export const itemColorOptions = [
  { value: 'Vermelho', label: 'Vermelho', color: '#e60000' },
  { value: 'Preto', label: 'Preto', color: '#111111' },
  { value: 'Branco', label: 'Branco', color: '#ffffff', borderColor: '#cbd5e0' },
  { value: 'Azul', label: 'Azul', color: '#2563eb' },
  { value: 'Verde', label: 'Verde', color: '#16a34a' },
  { value: 'Rosa', label: 'Rosa', color: '#ec4899' },
  { value: 'Amarelo', label: 'Amarelo', color: '#facc15' },
  { value: 'Dourado', label: 'Dourado', color: '#d4af37' },
  { value: 'Prata', label: 'Prata', color: '#c0c0c0' },
  { value: 'Roxo', label: 'Roxo', color: '#7e22ce' },
  { value: 'Nude', label: 'Nude', color: '#e3bc9a' },
  { value: 'Bege', label: 'Bege', color: '#d6c6a8' },
  { value: 'Marrom', label: 'Marrom', color: '#7c2d12' },
  { value: 'Cinza', label: 'Cinza', color: '#6b7280' },
  { value: 'Laranja', label: 'Laranja', color: '#f97316' },
  { value: 'Estampado', label: 'Estampado', color: 'linear-gradient(135deg, #e60000 0 25%, #2563eb 25% 50%, #facc15 50% 75%, #16a34a 75%)' }
];

export const itemColorFilterOptions = [
  { value: '', label: 'Todas Cores', color: '#ffffff', borderColor: '#cbd5e0' },
  ...itemColorOptions
];

export const findItemColorOption = value =>
  itemColorOptions.find(option => option.value === value) || null;

export const formatItemColorOption = option => (
  <Flex align="center">
    <Box
      w="18px"
      h="18px"
      mr={2}
      rounded="full"
      bg={option.color}
      border="1px solid"
      borderColor={option.borderColor || 'gray.300'}
      flexShrink={0}
    />
    <Text>{option.label}</Text>
  </Flex>
);
