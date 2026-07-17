import React from 'react';
import { Stack } from '@chakra-ui/react';

const Card = props => (
  <Stack
    backgroundColor="surface.card"
    align="start"
    boxShadow="card"
    borderRadius="lg"
    border="1px"
    borderColor="gray.200"
    px={6}
    py={4}
    minH="xs"
    {...props}
  />
);

export default Card;
