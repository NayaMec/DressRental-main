import React from 'react';
import { Box, Flex, Heading, Stack, Text } from '@chakra-ui/react';

const SectionCard = ({ title, description, icon, children, ...rest }) => (
  <Stack
    bg="surface.card"
    border="1px solid"
    borderColor="gray.200"
    borderRadius="lg"
    boxShadow="card"
    spacing={4}
    p={5}
    minW={0}
    {...rest}
  >
    {(title || description || icon) && (
      <Flex align="flex-start" gap={3} minW={0}>
        {icon && (
          <Flex
            align="center"
            justify="center"
            bg="brand.50"
            color="brand.500"
            rounded="full"
            boxSize={9}
            flexShrink={0}
          >
            <Box as={icon} />
          </Flex>
        )}
        <Stack spacing={1} minW={0}>
          {title && (
            <Heading size="sm" color="text.primary" whiteSpace="normal">
              {title}
            </Heading>
          )}
          {description && (
            <Text color="text.secondary" fontSize="sm" whiteSpace="normal">
              {description}
            </Text>
          )}
        </Stack>
      </Flex>
    )}
    {children}
  </Stack>
);

export default SectionCard;
