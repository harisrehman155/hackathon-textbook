import type {ReactNode} from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import Heading from '@theme/Heading';

import styles from './index.module.css';

function HomepageHeader() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <header className={clsx('hero hero--primary', styles.heroBanner)}>
      <div className="container">
        <Heading as="h1" className="hero__title">
          {siteConfig.title}
        </Heading>
        <p className="hero__subtitle">{siteConfig.tagline}</p>
        <div className={styles.buttons}>
          <Link
            className="button button--secondary button--lg"
            to="/docs/intro">
            Start Reading
          </Link>
        </div>
      </div>
    </header>
  );
}

function Features() {
  const features = [
    {
      title: 'ROS 2 Foundations',
      description: 'Master the Robot Operating System - the middleware that connects sensors, actuators, and AI models in modern robotics.',
    },
    {
      title: 'Simulation & Digital Twins',
      description: 'Build and test robots in Gazebo and NVIDIA Isaac Sim before deploying to physical hardware.',
    },
    {
      title: 'Vision-Language-Action',
      description: 'Combine LLMs with robotic control to build humanoids that understand voice commands and interact naturally.',
    },
  ];

  return (
    <section style={{ padding: '4rem 0' }}>
      <div className="container">
        <div className="row">
          {features.map((f, i) => (
            <div key={i} className="col col--4" style={{ marginBottom: '2rem' }}>
              <div style={{ padding: '0 1rem' }}>
                <Heading as="h3">{f.title}</Heading>
                <p>{f.description}</p>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

export default function Home(): ReactNode {
  const {siteConfig} = useDocusaurusContext();
  return (
    <Layout
      title="Home"
      description="AI-native textbook for Physical AI & Humanoid Robotics">
      <HomepageHeader />
      <main>
        <Features />
      </main>
    </Layout>
  );
}
