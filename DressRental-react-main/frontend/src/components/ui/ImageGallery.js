import React from 'react';
import { Badge, Box, Flex, Image, Stack } from '@chakra-ui/react';

const ImageGallery = ({ images = [], fallback = '/static/img/item/default.png', alt = 'Imagem' }) => {
  const [selected, setSelected] = React.useState(0);
  const current = images[selected] || fallback;

  return (
    <Stack spacing={3}>
      <Box position="relative" bg="surface.muted" borderRadius="lg" overflow="hidden">
        <Image src={current} alt={alt} w="100%" maxH="420px" objectFit="contain" fallbackSrc={fallback} />
        <Badge position="absolute" right={3} top={3} bg="white">
          {Math.min(selected + 1, images.length || 1)}/{images.length || 1}
        </Badge>
      </Box>
      {images.length > 1 && (
        <Flex gap={2} overflowX="auto">
          {images.map((image, index) => (
            <Image
              key={image}
              src={image}
              alt={`${alt} ${index + 1}`}
              boxSize="64px"
              objectFit="cover"
              borderRadius="md"
              border="2px solid"
              borderColor={selected === index ?'brand.400' : 'gray.200'}
              cursor="pointer"
              onClick={() => setSelected(index)}
            />
          ))}
        </Flex>
      )}
    </Stack>
  );
};

export default ImageGallery;
