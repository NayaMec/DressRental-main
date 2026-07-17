import React from 'react';
import { Box, Flex, Heading, Stack, Text } from '@chakra-ui/react';

const MetricCard = ({ icon, title, value, variation, description, ...rest }) => (
  <Flex
    bg="surface.card"
    border="1px solid"
    borderColor="gray.200"
    borderRadius="lg"
    boxShadow="card"
    align="center"
    gap={4}
    p={5}
    minH="112px"
    minW={0}
    {...rest}
  >
    {icon && (
      <Flex
        align="center"
        justify="center"
        bg="brand.50"
        color="brand.500"
        rounded="full"
        boxSize={12}
        flexShrink={0}
      >
        <Box as={icon} />
      </Flex>
    )}
    <Stack spacing={1} minW={0} flex="1">
      <Text color="text.secondary" fontSize="sm" fontWeight="600" whiteSpace="normal">
        {title}
      </Text>
      <Heading size="lg" lineHeight="1.15" wordBreak="break-word">
        {value ?? '-'}
      </Heading>
      {(variation || description) && (
        <Text color={variation ?'semantic.success' : 'text.secondary'} fontSize="xs" whiteSpace="normal">
          {variation || description}
        </Text>
      )}
    </Stack>
  </Flex>
);

export default MetricCard;
