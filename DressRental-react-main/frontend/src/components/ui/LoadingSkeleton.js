import React from 'react';
import { Skeleton, SkeletonCircle, Stack } from '@chakra-ui/react';

const LoadingSkeleton = ({ rows = 4, type = 'list', ...rest }) => {
  if (type === 'cards') {
    return (
      <Stack spacing={4} {...rest}>
        {Array.from({ length: rows }).map((_, index) => (
          <Skeleton key={index} h="96px" borderRadius="lg" />
        ))}
      </Stack>
    );
  }

  if (type === 'profile') {
    return (
      <Stack spacing={4} {...rest}>
        <SkeletonCircle size="20" />
        <Skeleton h="24px" w="60%" />
        <Skeleton h="16px" w="80%" />
      </Stack>
    );
  }

  return (
    <Stack spacing={3} {...rest}>
      {Array.from({ length: rows }).map((_, index) => (
        <Skeleton key={index} h="42px" borderRadius="md" />
      ))}
    </Stack>
  );
};

export default LoadingSkeleton;
