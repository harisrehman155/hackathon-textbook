import React from 'react';
import DocItem from '@theme-original/DocItem';
import type DocItemType from '@theme/DocItem';
import type { WrapperProps } from '@docusaurus/types';
import ChapterActions from '../../components/ChapterActions';

type Props = WrapperProps<typeof DocItemType>;

export default function DocItemWrapper(props: Props): React.ReactElement {
  return (
    <>
      <ChapterActions />
      <DocItem {...props} />
    </>
  );
}
