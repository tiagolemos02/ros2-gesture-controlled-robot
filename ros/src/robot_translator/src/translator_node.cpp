#include <iostream>
#include <rclcpp/rclcpp.hpp>
#include <geometry_msgs/msg/twist.hpp>

class TranslatorNode : public rclcpp::Node {
    public:
        TranslatorNode() : Node("translator_node"){
            // Criar um subscriber para o tópico /atc/orders
            subscription = this->create_subscription<geometry_msgs::msg::Twist>(
                "/atc/orders", 10,
                std::bind(
                    &TranslatorNode::callback,
                    this,
                    std::placeholders::_1
                )
            );

            // Criar um publisher para o tópico /cmd_vel
            publisher = this->create_publisher<geometry_msgs::msg::Twist>("/cmd_vel", 10);
        }

        void callback(const geometry_msgs::msg::Twist::SharedPtr msg){
            publisher->publish(*msg);
        }

    private:
        rclcpp::Subscription<geometry_msgs::msg::Twist>::SharedPtr subscription;
        rclcpp::Publisher<geometry_msgs::msg::Twist>::SharedPtr publisher;
};


int main(int argc, char * argv[]){
  rclcpp::init(argc, argv);
  auto node = std::make_shared<TranslatorNode>();
  rclcpp::spin(node);
  rclcpp::shutdown();
  return 0;
}
