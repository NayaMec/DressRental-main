import React from 'react';
import { Box, Button, Heading, Stack, Text } from '@chakra-ui/react';

const EmptyState = ({ icon, title, description, action, ...rest }) => (
  <Stack align="center" color="text.secondary" py={12} spacing={3} textAlign="center" {...rest}>
    {icon && <Box as={icon} color="brand.400" boxSize={8} />}
    <Heading color="text.primary" size="sm">
      {title}
    </Heading>
    {description && <Text maxW="md">{description}</Text>}
    {action && (
      <Button size="sm" colorScheme="blue" {...action}>
        {action.label}
      </Button>
    )}
  </Stack>
);

export default EmptyState;
